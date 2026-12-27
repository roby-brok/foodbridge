from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from listings.models import Listing


class ListingPageTests(TestCase):
    """FB-05: the page that shows one listing with its status."""

    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(
            username="maria", role=User.Role.DONOR, organisation="Example Supermarket"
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
        return Listing.objects.create(**{**fields, **changes})

    def open(self, listing):
        self.client.force_login(self.donor)
        return self.client.get(reverse("listing", args=[listing.pk]))

    def test_an_anonymous_user_is_sent_to_the_login_page(self):
        page = reverse("listing", args=[self.make_listing().pk])
        self.assertRedirects(self.client.get(page), f"{reverse('login')}?next={page}")

    def test_every_role_can_open_a_listing(self):
        page = reverse("listing", args=[self.make_listing().pk])
        for role in User.Role:
            with self.subTest(role=role):
                self.client.force_login(User.objects.create_user(username=f"a-{role}", role=role))
                self.assertEqual(self.client.get(page).status_code, 200)

    def test_a_listing_that_does_not_exist_gives_a_404(self):
        self.client.force_login(self.donor)
        self.assertEqual(self.client.get(reverse("listing", args=[999])).status_code, 404)

    def test_the_page_shows_the_details(self):
        response = self.open(self.make_listing(description="Carrots and leeks."))
        for text in (
            "Mixed vegetables",
            "Example Supermarket",
            "Fruit and veg",
            "12 kg",
            "12 High Street, Northtown NT1 2AB",
            "Carrots and leeks.",
        ):
            with self.subTest(text=text):
                self.assertContains(response, text)

    def test_the_deadline_is_shown_in_uk_time_in_summer_too(self):
        # 17:00 UTC in July is 18:00 in the UK
        deadline = datetime(2026, 7, 1, 17, 0, tzinfo=ZoneInfo("UTC"))
        self.assertContains(self.open(self.make_listing(collection_deadline=deadline)), "Wed 1 Jul 2026, 18:00")

    def test_an_empty_description_leaves_no_empty_heading(self):
        self.assertNotContains(self.open(self.make_listing()), "Description")

    def test_a_late_listing_shows_expired_while_available_is_still_saved(self):
        listing = self.make_listing(collection_deadline=timezone.now() - timedelta(minutes=1))
        response = self.open(listing)
        self.assertContains(response, '<span class="status">Expired</span>', html=True)
        self.assertNotContains(response, "Available")

    def test_a_listing_knows_its_own_page(self):
        # Django uses this after a form is saved, and for "View on site" in the admin site
        listing = self.make_listing()
        self.assertEqual(listing.get_absolute_url(), reverse("listing", args=[listing.pk]))

    def test_the_food_list_links_to_the_page(self):
        listing = self.make_listing()
        self.client.force_login(self.donor)
        link = f'<a href="{listing.get_absolute_url()}">Mixed vegetables</a>'
        self.assertContains(self.client.get(reverse("listings")), link, html=True)
