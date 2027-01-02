from datetime import timedelta

from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from listings.models import Listing
from reservations.exceptions import CollectionNotConfirmed, OnlyForTheDonor
from reservations.models import Reservation
from reservations.service import ReservationService
from reservations.test_pages import ReservationPagesTestCase
from reservations.test_rules import DEADLINE, MINUTE, FakeReservations, make_people_and_food


class ConfirmRulesTests(SimpleTestCase):
    """FB-14: the rules, without a database."""

    def setUp(self):
        self.donor, self.charity, self.other, self.listing = make_people_and_food()
        self.repository = FakeReservations()
        self.reservation = self.repository.add(self.listing, self.charity, DEADLINE - MINUTE)
        self.now = DEADLINE - MINUTE
        self.service = ReservationService(self.repository, clock=lambda: self.now)

    def assertRefused(self, error, message, user=None):
        with self.assertRaisesMessage(error, message):
            self.service.confirm_collection(self.listing, user or self.donor)
        self.assertNotEqual(self.listing.status, Listing.Status.COLLECTED)

    def test_the_donor_and_an_admin_can_confirm_until_the_last_minute(self):
        for user in (self.donor, User(pk=9, role=User.Role.ADMIN)):
            with self.subTest(user=user):
                self.setUp()
                self.service.confirm_collection(self.listing, user)
                self.assertEqual(self.listing.status, Listing.Status.COLLECTED)
                self.assertEqual(self.reservation.status, Reservation.Status.COLLECTED)

    def test_nobody_else_can_confirm(self):
        for user in (self.charity, self.other, User(pk=9, role=User.Role.DONOR)):
            with self.subTest(user=user):
                self.assertRefused(OnlyForTheDonor, "Only the donor of this food can confirm", user=user)

    def test_the_deadline_and_later_are_refused(self):
        for self.now in (DEADLINE, DEADLINE + MINUTE):
            with self.subTest(now=self.now):
                self.assertRefused(CollectionNotConfirmed, "The deadline has passed")
        self.assertEqual(self.reservation.status, Reservation.Status.ACTIVE)

    def test_food_without_a_reservation_is_refused(self):
        self.repository.saved = []
        self.assertRefused(CollectionNotConfirmed, "This food has no active reservation")


class ConfirmPageTests(ReservationPagesTestCase):
    """FB-14: the button on the listing page."""

    def setUp(self):
        super().setUp()
        Listing.objects.update(status=Listing.Status.RESERVED)
        self.reservation = Reservation.objects.create(
            listing=self.listing, recipient=self.charity, collection_time=timezone.now() + timedelta(hours=2)
        )
        self.page = self.listing.get_absolute_url()
        self.confirm = reverse("confirm_collection", args=[self.listing.pk])
        self.client.force_login(self.donor)

    def test_the_donor_confirms_while_the_switch_is_off(self):
        # the switch of FB-29 stops only new reservations
        response = self.client.post(self.confirm, follow=True)
        self.assertRedirects(response, self.page)
        self.assertContains(response, "You have confirmed the collection.")
        self.assertNotContains(response, self.confirm)
        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.status, Reservation.Status.COLLECTED)

    def test_pressing_twice_gives_a_message_and_changes_nothing(self):
        self.client.post(self.confirm)
        response = self.client.post(self.confirm, follow=True)
        self.assertContains(response, "This food has no active reservation")
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.status, Listing.Status.COLLECTED)

    def test_only_the_donor_and_an_admin_see_the_button(self):
        other_donor = User.objects.create_user(username="other_donor", role=User.Role.DONOR)
        people = ((self.donor, True), (self.admin, True), (self.charity, False), (self.other, False), (other_donor, False))
        for user, shown in people:
            with self.subTest(user=user):
                self.client.force_login(user)
                self.assertEqual(self.confirm in self.client.get(self.page).content.decode(), shown)

    def test_there_is_no_button_after_the_deadline_or_without_a_reservation(self):
        Listing.objects.update(collection_deadline=timezone.now() - timedelta(minutes=1))
        self.assertNotContains(self.client.get(self.page), self.confirm)
        self.reservation.delete()
        Listing.objects.update(
            collection_deadline=timezone.now() + timedelta(days=1), status=Listing.Status.AVAILABLE
        )
        self.assertNotContains(self.client.get(self.page), self.confirm)

    def test_opening_the_link_confirms_nothing(self):
        self.assertEqual(self.client.get(self.confirm).status_code, 405)
        self.reservation.refresh_from_db()
        self.assertEqual(self.reservation.status, Reservation.Status.ACTIVE)

    def test_an_anonymous_user_is_sent_to_the_login_page(self):
        self.client.logout()
        self.assertRedirects(self.client.post(self.confirm), f"{reverse('login')}?next={self.confirm}")

    def test_a_listing_that_does_not_exist_gives_a_404(self):
        self.assertEqual(self.client.post(reverse("confirm_collection", args=[999])).status_code, 404)
