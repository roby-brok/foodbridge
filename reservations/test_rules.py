from copy import copy
from datetime import datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.test import SimpleTestCase, TestCase

from accounts.models import User
from listings.models import Listing
from reservations.exceptions import (
    CollectionNotConfirmed,
    CollectionTimeRefused,
    FoodNotAvailable,
    NotYourReservation,
    OnlyForCharities,
    ReservationNotActive,
)
from reservations.models import Reservation
from reservations.repository import DatabaseReservations, ReservationRepository
from reservations.service import ReservationService

NOON = datetime(2026, 12, 22, 12, 0, tzinfo=ZoneInfo("Europe/London"))
DEADLINE = NOON + timedelta(hours=6)
MINUTE = timedelta(minutes=1)


class FakeReservations(ReservationRepository):
    """Keeps the reservations in a list, so that the rules are tested without a database."""

    def __init__(self):
        self.saved = []

    def add(self, listing, recipient, collection_time):
        if self.active_for(listing):
            raise FoodNotAvailable
        reservation = Reservation(listing=listing, recipient=recipient, collection_time=collection_time)
        listing.status = Listing.Status.RESERVED
        self.saved.append(reservation)
        return reservation

    def cancel(self, reservation, listing_status):
        if reservation not in self.saved or reservation.status != Reservation.Status.ACTIVE:
            raise ReservationNotActive
        reservation.status = Reservation.Status.CANCELLED
        reservation.listing.status = listing_status

    def active_for(self, listing):
        return next((r for r in self.saved if r.listing_id == listing.pk and r.status == "active"), None)

    def active_of(self, recipient):
        return [r for r in self.saved if r.recipient_id == recipient.pk and r.status == "active"]

    def collect(self, reservation):
        if reservation not in self.saved or self.active_for(reservation.listing) is not reservation:
            raise CollectionNotConfirmed
        reservation.status = Reservation.Status.COLLECTED
        reservation.listing.status = Listing.Status.COLLECTED


def make_people_and_food():
    return (
        User(pk=1, username="maria", role=User.Role.DONOR),
        User(pk=2, username="samuel", role=User.Role.RECIPIENT),
        User(pk=3, username="other", role=User.Role.RECIPIENT),
        Listing(
            pk=1,
            donor_id=1,
            title="Mixed vegetables",
            category=Listing.Category.FRUIT_VEG,
            quantity=12,
            unit=Listing.Unit.KG,
            location="Northtown",
            collection_deadline=DEADLINE,
        ),
    )


class ReserveRulesTests(SimpleTestCase):
    """FB-07: SimpleTestCase does not allow any database query."""

    def setUp(self):
        self.donor, self.charity, _, self.listing = make_people_and_food()
        self.repository = FakeReservations()
        self.service = ReservationService(self.repository, clock=lambda: NOON)

    def assertRefused(self, error, message, user=None, collection_time=DEADLINE - MINUTE):
        with self.assertRaisesMessage(error, message):
            self.service.reserve(self.listing, user or self.charity, collection_time)
        self.assertEqual(self.repository.saved, [])

    def test_a_charity_reserves_the_food(self):
        reservation = self.service.reserve(self.listing, self.charity, NOON + timedelta(hours=5))
        self.assertEqual(self.repository.saved, [reservation])
        self.assertEqual(reservation.recipient, self.charity)
        self.assertEqual(reservation.collection_time, NOON + timedelta(hours=5))
        self.assertEqual(self.listing.status, Listing.Status.RESERVED)

    def test_the_first_and_the_last_minute_are_allowed(self):
        for collection_time in (NOON + MINUTE, DEADLINE - MINUTE):
            with self.subTest(collection_time=collection_time):
                self.setUp()
                self.service.reserve(self.listing, self.charity, collection_time)
                self.assertEqual(len(self.repository.saved), 1)

    def test_now_and_earlier_are_refused(self):
        for collection_time in (NOON - MINUTE, NOON):
            with self.subTest(collection_time=collection_time):
                self.assertRefused(
                    CollectionTimeRefused,
                    "The collection time must be in the future.",
                    collection_time=collection_time,
                )

    def test_the_deadline_and_later_are_refused(self):
        for collection_time in (DEADLINE, DEADLINE + MINUTE):
            with self.subTest(collection_time=collection_time):
                self.assertRefused(
                    CollectionTimeRefused,
                    "The collection time must be before the deadline.",
                    collection_time=collection_time,
                )

    def test_a_donor_and_an_admin_are_refused(self):
        for role in (User.Role.DONOR, User.Role.ADMIN):
            with self.subTest(role=role):
                self.assertRefused(OnlyForCharities, "Only a charity can reserve food.", user=User(pk=9, role=role))

    def test_only_available_food_can_be_reserved(self):
        for status in ("reserved", "collected", "expired"):
            with self.subTest(status=status):
                self.listing.status = status
                self.assertRefused(FoodNotAvailable, "This food is no longer available.")


class CancelRulesTests(SimpleTestCase):
    """FB-08: only that charity or an admin, as long as the reservation is active."""

    def setUp(self):
        self.donor, self.charity, self.other, self.listing = make_people_and_food()
        self.now = NOON
        self.service = ReservationService(FakeReservations(), clock=lambda: self.now)
        self.reservation = self.service.reserve(self.listing, self.charity, NOON + timedelta(hours=5))

    def test_the_charity_and_an_admin_can_cancel(self):
        for user in (self.charity, User(pk=9, role=User.Role.ADMIN)):
            with self.subTest(user=user):
                self.setUp()
                self.service.cancel(self.reservation, user)
                self.assertEqual(self.reservation.status, Reservation.Status.CANCELLED)
                self.assertEqual(self.listing.status, Listing.Status.AVAILABLE)

    def test_nobody_else_can_cancel(self):
        for user in (self.other, self.donor):
            with self.subTest(user=user):
                with self.assertRaises(NotYourReservation):
                    self.service.cancel(self.reservation, user)
                self.assertEqual(self.reservation.status, Reservation.Status.ACTIVE)
                self.assertEqual(self.listing.status, Listing.Status.RESERVED)

    def test_the_food_is_expired_from_the_deadline_on(self):
        for now, status in ((DEADLINE - MINUTE, "available"), (DEADLINE, "expired"), (DEADLINE + MINUTE, "expired")):
            with self.subTest(now=now):
                self.setUp()
                self.now = now
                self.service.cancel(self.reservation, self.charity)
                self.assertEqual(self.listing.status, status)

    def test_cancelled_food_can_be_reserved_again_by_the_same_charity(self):
        self.service.cancel(self.reservation, self.charity)
        self.service.reserve(self.listing, self.charity, NOON + timedelta(hours=5))
        self.assertEqual(self.listing.status, Listing.Status.RESERVED)


class RepositoryTests:
    """The same checks run on the real repository and on the fake one, so the fake behaves like the real one."""

    def reserve(self, listing, charity):
        return self.repository.add(listing, charity, DEADLINE - MINUTE)

    def test_a_new_reservation_is_active_and_the_food_is_reserved(self):
        reservation = self.reserve(self.listing, self.charity)
        self.assertEqual(reservation.status, Reservation.Status.ACTIVE)
        self.assertEqual(reservation.listing.status, Listing.Status.RESERVED)
        self.assertEqual(self.repository.active_for(self.listing), reservation)

    def test_free_food_has_no_reservation(self):
        self.assertIsNone(self.repository.active_for(self.listing))

    def test_a_charity_finds_only_its_own_reservations(self):
        reservation = self.reserve(self.listing, self.charity)
        self.assertEqual(list(self.repository.active_of(self.charity)), [reservation])
        self.assertEqual(list(self.repository.active_of(self.other)), [])

    def test_food_that_changed_in_the_meantime_is_refused(self):
        # both charities read the listing while it was still available
        slower_copy = copy(self.listing)
        reservation = self.reserve(self.listing, self.charity)
        with self.assertRaises(FoodNotAvailable):
            self.reserve(slower_copy, self.other)
        self.assertEqual(self.repository.active_for(self.listing), reservation)
        self.assertEqual(list(self.repository.active_of(self.other)), [])

    def test_a_cancelled_reservation_is_not_active_and_the_food_gets_its_new_status(self):
        reservation = self.reserve(self.listing, self.charity)
        self.repository.cancel(reservation, Listing.Status.AVAILABLE)
        self.assertEqual(reservation.status, Reservation.Status.CANCELLED)
        self.assertEqual(reservation.listing.status, Listing.Status.AVAILABLE)
        self.assertIsNone(self.repository.active_for(self.listing))

    def test_a_reservation_is_cancelled_only_once(self):
        reservation = self.reserve(self.listing, self.charity)
        self.repository.cancel(reservation, Listing.Status.EXPIRED)
        with self.assertRaises(ReservationNotActive):
            self.repository.cancel(reservation, Listing.Status.AVAILABLE)
        self.assertEqual(reservation.listing.status, Listing.Status.EXPIRED)

    def test_a_collected_reservation_cannot_be_cancelled(self):
        reservation = self.reserve(self.listing, self.charity)
        self.repository.collect(reservation)
        with self.assertRaises(ReservationNotActive):
            self.repository.cancel(reservation, Listing.Status.AVAILABLE)
        self.assertEqual(reservation.listing.status, Listing.Status.COLLECTED)

    def test_a_collection_changes_the_reservation_and_the_food_once(self):
        reservation = self.reserve(self.listing, self.charity)
        self.repository.collect(reservation)
        self.assertEqual(reservation.status, Reservation.Status.COLLECTED)
        self.assertEqual(reservation.listing.status, Listing.Status.COLLECTED)
        self.assertIsNone(self.repository.active_for(self.listing))
        with self.assertRaises(CollectionNotConfirmed):
            self.repository.collect(reservation)


class FakeRepositoryTests(RepositoryTests, SimpleTestCase):
    def setUp(self):
        _, self.charity, self.other, self.listing = make_people_and_food()
        self.repository = FakeReservations()


class DatabaseRepositoryTests(RepositoryTests, TestCase):
    def setUp(self):
        donor, self.charity, self.other, self.listing = make_people_and_food()
        for row in (donor, self.charity, self.other, self.listing):
            row.save(force_insert=True)
        self.repository = DatabaseReservations()

    def test_the_food_is_saved_as_reserved(self):
        # an hour ago, because two times in a row can be the same on Windows
        before = self.listing.updated_at - timedelta(hours=1)
        Listing.objects.update(updated_at=before)
        self.reserve(self.listing, self.charity)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.RESERVED)
        self.assertGreater(self.listing.updated_at, before)

    def test_if_one_of_the_two_changes_fails_nothing_is_saved(self):
        with patch.object(Reservation.objects, "create", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            self.reserve(self.listing, self.charity)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.AVAILABLE)
        self.assertIsNone(self.repository.active_for(self.listing))

    def test_a_page_that_was_open_too_long_changes_nothing(self):
        # somebody else cancelled it, and the food expired, after this page read the reservation
        reservation = self.reserve(self.listing, self.charity)
        Reservation.objects.update(status=Reservation.Status.CANCELLED)
        Listing.objects.update(status=Listing.Status.EXPIRED)
        with self.assertRaises(ReservationNotActive):
            self.repository.cancel(reservation, Listing.Status.AVAILABLE)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.EXPIRED)

    def test_cancelling_saves_both_changes(self):
        reservation = self.reserve(self.listing, self.charity)
        self.repository.cancel(reservation, Listing.Status.AVAILABLE)
        reservation = Reservation.objects.get()
        self.assertEqual(reservation.status, Reservation.Status.CANCELLED)
        self.assertEqual(reservation.listing.status, Listing.Status.AVAILABLE)

    def test_if_the_listing_cannot_be_saved_the_reservation_stays_active(self):
        reservation = self.reserve(self.listing, self.charity)
        with patch.object(Listing.objects, "filter", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            self.repository.cancel(reservation, Listing.Status.AVAILABLE)
        self.assertEqual(Reservation.objects.get().status, Reservation.Status.ACTIVE)

    def test_a_collection_is_saved_in_both_tables(self):
        reservation = self.reserve(self.listing, self.charity)
        self.repository.collect(reservation)
        self.listing.refresh_from_db()
        reservation.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.COLLECTED)
        self.assertEqual(reservation.status, Reservation.Status.COLLECTED)

    def test_a_reservation_cancelled_in_the_meantime_cannot_be_collected(self):
        # the donor read the page before the charity cancelled, and the food is still saved as reserved
        reservation = self.reserve(self.listing, self.charity)
        Reservation.objects.update(status=Reservation.Status.CANCELLED)
        with self.assertRaises(CollectionNotConfirmed):
            self.repository.collect(reservation)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.RESERVED)

    def test_if_the_food_expired_in_the_meantime_nothing_is_saved(self):
        reservation = self.reserve(self.listing, self.charity)
        Listing.objects.update(status=Listing.Status.EXPIRED)
        with self.assertRaises(CollectionNotConfirmed):
            self.repository.collect(reservation)
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.ACTIVE)

    def test_cancelled_and_collected_reservations_are_not_active(self):
        for status in ("cancelled", "collected"):
            Reservation.objects.create(
                listing=self.listing, recipient=self.charity, collection_time=NOON, status=status
            )
        self.assertIsNone(self.repository.active_for(self.listing))
        self.assertEqual(list(self.repository.active_of(self.charity)), [])
