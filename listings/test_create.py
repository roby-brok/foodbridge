from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from listings.forms import ListingForm
from listings.models import Listing


class CreateListingTests(TestCase):
    """FB-03: the form that a donor uses to offer food."""

    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(username="maria", role=User.Role.DONOR)
        cls.other_donor = User.objects.create_user(username="paul", role=User.Role.DONOR)
        cls.admin = User.objects.create_user(username="staff", role=User.Role.ADMIN)

    def setUp(self):
        self.client.force_login(self.donor)

    def create(self, **changes):
        data = {
            "title": "Mixed vegetables",
            "category": "fruit_veg",
            "quantity": "12",
            "unit": "kg",
            "location": "12 High Street, Northtown NT1 2AB",
            "collection_deadline": (timezone.localtime() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
        }
        return self.client.post(reverse("create_listing"), {**data, **changes})

    def test_a_new_listing_belongs_to_the_donor_and_opens_the_list(self):
        self.assertRedirects(self.create(), reverse("listings"))
        self.assertEqual(Listing.objects.get().donor, self.donor)

    def test_nobody_can_choose_another_donor_or_status(self):
        self.create(donor=self.other_donor.pk, status="collected")
        listing = Listing.objects.get()
        self.assertEqual((listing.donor, listing.status), (self.donor, Listing.Status.AVAILABLE))

    def test_an_admin_can_open_the_form_but_not_offer_food(self):
        # admins open every page (FB-02), but the donor of a listing must have the donor role (docs/erd.md)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("create_listing")).status_code, 200)
        self.assertContains(self.create(), "Only a donor can offer food.")
        self.assertFalse(Listing.objects.exists())

    def test_a_quantity_below_one_has_a_clear_message(self):
        for quantity in ("0", "-1"):
            with self.subTest(quantity=quantity):
                form = self.create(quantity=quantity).context["form"]
                self.assertFormError(form, "quantity", "The quantity must be above 0.")

    def test_the_deadline_is_uk_time_in_summer_too(self):
        # 18:00 in the UK in July is 17:00 UTC
        year = timezone.localtime().year + 1
        self.create(collection_deadline=f"{year}-07-01T18:00")
        self.assertEqual(
            Listing.objects.get().collection_deadline, datetime(year, 7, 1, 17, 0, tzinfo=ZoneInfo("UTC"))
        )

    def test_a_saved_deadline_fits_the_date_picker(self):
        # the picker stays empty for any other format, and FB-04 opens this form with a saved listing
        deadline = datetime(2099, 1, 2, 18, 0, tzinfo=ZoneInfo("Europe/London"))
        form = ListingForm(instance=Listing(collection_deadline=deadline))
        self.assertIn('value="2099-01-02T18:00"', str(form["collection_deadline"]))

    def test_a_mistake_does_not_empty_the_form(self):
        response = self.create(quantity="0", collection_deadline="2099-01-02T18:00")
        self.assertContains(response, 'value="2099-01-02T18:00"')
        self.assertContains(response, 'value="Mixed vegetables"')


class ListingListTests(TestCase):
    """FB-03: every logged-in user can see the food that is on offer."""

    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(
            username="maria", role=User.Role.DONOR, organisation="Example Supermarket"
        )
        cls.charity = User.objects.create_user(username="samuel", role=User.Role.RECIPIENT)

    def make_listing(self, title, **changes):
        fields = {
            "donor": self.donor,
            "category": Listing.Category.BAKERY,
            "quantity": 40,
            "unit": Listing.Unit.ITEMS,
            "location": "3 Mill Lane, Northtown NT1 5CD",
            "collection_deadline": timezone.now() + timedelta(days=1),
        }
        return Listing.objects.create(title=title, **{**fields, **changes})

    def open_list(self, user):
        self.client.force_login(user)
        return self.client.get(reverse("listings"))

    def test_an_anonymous_user_is_sent_to_the_login_page(self):
        self.assertRedirects(self.client.get(reverse("listings")), f"{reverse('login')}?next={reverse('listings')}")

    def test_a_card_shows_what_a_charity_needs(self):
        self.make_listing("Bread rolls")
        response = self.open_list(self.charity)
        for text in ("Bread rolls", "Available", "40 items", "Bakery", "3 Mill Lane, Northtown NT1 5CD", "Example Supermarket"):
            with self.subTest(text=text):
                self.assertContains(response, text)

    def test_only_food_that_can_still_be_collected_is_listed(self):
        self.make_listing("Bread rolls")
        self.make_listing("Too late", collection_deadline=timezone.now() - timedelta(minutes=1))
        for status in ("reserved", "collected", "expired"):
            self.make_listing(f"Already {status}", status=status)
        shown = self.open_list(self.charity).context["listings"]
        self.assertEqual([listing.title for listing in shown], ["Bread rolls"])

    def test_an_empty_list_says_so(self):
        self.assertContains(self.open_list(self.charity), "There is no food on offer right now.")

    def test_only_a_donor_has_create_listing_in_the_menu(self):
        link = f'href="{reverse("create_listing")}"'
        self.assertContains(self.open_list(self.donor), link)
        self.assertNotContains(self.open_list(self.charity), link)
