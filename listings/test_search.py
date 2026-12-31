from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from listings.models import Listing


class SearchTests(TestCase):
    """FB-06: the filters on top of the food list."""

    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(username="maria", role=User.Role.DONOR)
        cls.charity = User.objects.create_user(username="samuel", role=User.Role.RECIPIENT)
        cls.make_listing("Mixed Vegetables", "carrots, potatoes", Listing.Category.FRUIT_VEG, "Northtown NT1", 3)
        cls.make_listing("Bread and rolls", "baked today", Listing.Category.BAKERY, "Northtown NT1", 2)
        cls.make_listing("White bread", "sliced", Listing.Category.BAKERY, "Southtown ST4", 1)

    @classmethod
    def make_listing(cls, title, description, category, location, hours, **changes):
        return Listing.objects.create(
            donor=cls.donor,
            title=title,
            description=description,
            category=category,
            quantity=5,
            unit=Listing.Unit.KG,
            location=location,
            collection_deadline=timezone.now() + timedelta(hours=hours),
            **changes,
        )

    def setUp(self):
        self.client.force_login(self.charity)

    def search(self, **filters):
        return self.client.get(reverse("listings"), filters)

    def assertFound(self, response, *titles):
        self.assertEqual([listing.title for listing in response.context["listings"]], list(titles))

    def test_empty_filters_are_ignored(self):
        everything = ("White bread", "Bread and rolls", "Mixed Vegetables")
        self.assertFound(self.search(), *everything)
        self.assertFound(self.search(text="", category="", location=""), *everything)
        self.assertFound(self.search(text="  ", location="  "), *everything)

    def test_text_looks_in_the_title_and_the_description(self):
        self.assertFound(self.search(text="VEG"), "Mixed Vegetables")
        self.assertFound(self.search(text="Carrots"), "Mixed Vegetables")

    def test_text_does_not_look_in_the_location(self):
        self.assertFound(self.search(text="Northtown"))

    def test_the_location_can_be_a_postcode(self):
        self.assertFound(self.search(location="st4"), "White bread")

    def test_all_three_filters_work_together(self):
        self.assertFound(self.search(text="bread", category="bakery", location="north"), "Bread and rolls")
        self.assertFound(self.search(text="bread", category="fruit_veg", location="north"))

    def test_a_search_never_finds_food_that_cannot_be_reserved(self):
        self.make_listing("Late bread", "", Listing.Category.BAKERY, "Northtown", -1)
        for status in ("reserved", "collected", "expired"):
            self.make_listing(f"{status} bread", "", Listing.Category.BAKERY, "Northtown", 1, status=status)
        self.assertFound(self.search(text="bread"), "White bread", "Bread and rolls")

    def test_the_page_says_how_many_listings_it_found(self):
        self.assertContains(self.search(), "3 listings")
        self.assertContains(self.search(text="veg"), "<p>1 listing</p>", html=True)

    def test_no_match_says_so_and_keeps_the_filters(self):
        response = self.search(text="cheese", category="dairy", location="Northtown")
        self.assertContains(response, "No food matches your search.")
        self.assertNotContains(response, "There is no food on offer right now.")
        self.assertContains(response, 'value="cheese"')
        self.assertContains(response, '<option value="dairy" selected>Dairy</option>', html=True)
        self.assertContains(response, 'value="Northtown"')

    def test_an_unknown_category_in_the_link_gives_a_message(self):
        response = self.search(category="cars")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Select a valid choice.")
        self.assertFound(response)

    def test_strange_text_is_only_text(self):
        for text in ("' OR 1=1 --", "%", "_", "<script>alert(1)</script>"):
            with self.subTest(text=text):
                response = self.search(text=text)
                self.assertFound(response)
                self.assertNotContains(response, "<script>")
