from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from listings.models import Listing


class ListingModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(
            username="maria",
            password="a-long-test-password",
            role=User.Role.DONOR,
            organisation="Example Supermarket",
        )

    def make_listing(self, **changes):
        fields = {
            "donor": self.donor,
            "title": "Mixed vegetables",
            "category": Listing.Category.FRUIT_VEG,
            "quantity": 12,
            "unit": Listing.Unit.KG,
            "location": "12 High Street, Northtown NT1 2AB",
            "collection_deadline": timezone.now() + timedelta(days=1),
        }
        fields.update(changes)
        return Listing(**fields)

    def test_a_new_listing_is_available(self):
        listing = self.make_listing()
        listing.save()
        listing.refresh_from_db()
        self.assertEqual(listing.status, Listing.Status.AVAILABLE)

    def test_a_valid_listing_passes_validation(self):
        # full_clean raises ValidationError if anything is wrong
        self.make_listing().full_clean()

    def test_description_is_optional(self):
        self.make_listing(description="").full_clean()

    def test_every_other_field_is_required(self):
        for field in ("title", "category", "unit", "location"):
            with self.subTest(field=field):
                with self.assertRaises(ValidationError) as caught:
                    self.make_listing(**{field: ""}).full_clean()
                self.assertIn(field, caught.exception.message_dict)
        for field in ("quantity", "collection_deadline"):
            with self.subTest(field=field):
                with self.assertRaises(ValidationError) as caught:
                    self.make_listing(**{field: None}).full_clean()
                self.assertIn(field, caught.exception.message_dict)

    def test_the_four_units(self):
        self.assertEqual(set(Listing.Unit.values), {"kg", "items", "boxes", "portions"})

    def test_the_four_statuses(self):
        self.assertEqual(set(Listing.Status.values), {"available", "reserved", "collected", "expired"})

    def test_quantity_zero_is_refused_by_validation(self):
        with self.assertRaises(ValidationError) as caught:
            self.make_listing(quantity=0).full_clean()
        self.assertIn("quantity", caught.exception.message_dict)

    def test_quantity_zero_is_refused_by_the_database(self):
        # the constraint protects us even if a view forgets full_clean
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make_listing(quantity=0).save()

    def test_an_unknown_status_is_refused_by_the_database(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make_listing(status="lost").save()

    def test_a_deadline_in_the_past_is_refused_with_a_clear_message(self):
        listing = self.make_listing(collection_deadline=timezone.now() - timedelta(hours=1))
        with self.assertRaises(ValidationError) as caught:
            listing.full_clean()
        self.assertEqual(
            caught.exception.message_dict["collection_deadline"],
            ["The collection deadline must be in the future."],
        )

    def test_a_donor_with_listings_cannot_be_deleted(self):
        # nothing is deleted: the admin report needs the history (docs/erd.md)
        self.make_listing().save()
        with self.assertRaises(ProtectedError):
            self.donor.delete()

    def test_only_a_donor_can_offer_food(self):
        # a foreign key cannot look at the role, so clean() does (docs/erd.md)
        for role in (User.Role.RECIPIENT, User.Role.ADMIN, ""):
            with self.subTest(role=role):
                user = User.objects.create_user(username=f"a-{role}", role=role)
                with self.assertRaisesMessage(ValidationError, "Only a donor can offer food."):
                    self.make_listing(donor=user).full_clean()
