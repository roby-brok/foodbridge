from datetime import timedelta

from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from listings.models import Listing
from reservations.models import Reservation


class ReservationModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(username="maria", role=User.Role.DONOR)
        cls.charity = User.objects.create_user(username="samuel", role=User.Role.RECIPIENT)
        cls.listing = Listing.objects.create(
            donor=cls.donor,
            title="Mixed vegetables",
            category=Listing.Category.FRUIT_VEG,
            quantity=12,
            unit=Listing.Unit.KG,
            location="12 High Street, Northtown NT1 2AB",
            collection_deadline=timezone.now() + timedelta(days=1),
        )

    def make_reservation(self, **changes):
        fields = {
            "listing": self.listing,
            "recipient": self.charity,
            "collection_time": timezone.now() + timedelta(hours=2),
        }
        return Reservation.objects.create(**{**fields, **changes})

    def test_a_new_reservation_is_active(self):
        reservation = self.make_reservation()
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.ACTIVE)

    def test_the_three_statuses(self):
        self.assertEqual(set(Reservation.Status.values), {"active", "cancelled", "collected"})

    def test_an_unknown_status_is_refused_by_the_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make_reservation(status="lost")

    def test_every_field_is_required_by_the_database(self):
        for field in ("listing", "recipient", "collection_time"):
            with self.subTest(field=field):
                with self.assertRaises(IntegrityError), transaction.atomic():
                    self.make_reservation(**{field: None})

    def test_a_reserved_listing_and_its_charity_cannot_be_deleted(self):
        self.make_reservation()
        for row in (self.listing, self.charity):
            with self.subTest(row=row):
                with self.assertRaises(ProtectedError):
                    row.delete()

    def test_a_cancelled_reservation_stays_in_the_history(self):
        self.make_reservation(status=Reservation.Status.CANCELLED)
        self.make_reservation()
        self.assertEqual(self.listing.reservations.count(), 2)
        self.assertEqual(self.charity.reservations.count(), 2)

    def test_the_nearest_collection_is_first(self):
        later = self.make_reservation(collection_time=timezone.now() + timedelta(hours=5))
        sooner = self.make_reservation(collection_time=timezone.now() + timedelta(hours=1))
        self.assertEqual(list(Reservation.objects.all()), [sooner, later])

    def test_the_text_says_what_is_reserved_and_for_whom(self):
        self.assertEqual(str(self.make_reservation()), "Mixed vegetables for samuel")


class ReservationAdminTests(TestCase):
    """Staff can look at reservations, but a change there would leave the listing with the wrong status."""

    def test_the_admin_site_shows_reservations_but_cannot_change_them(self):
        self.client.force_login(User.objects.create_superuser(username="staff"))
        self.assertEqual(self.client.get(reverse("admin:reservations_reservation_changelist")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:reservations_reservation_add")).status_code, 403)
