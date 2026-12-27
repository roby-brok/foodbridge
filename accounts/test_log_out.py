import re
from datetime import timedelta

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from listings.models import Listing

# What a browser needs to log out: the address, the hidden token and the button in one form
LOG_OUT_FORM = re.compile(
    r'<form[^>]* method="post" action="([^"]+)">\s*'
    r'<input type="hidden" name="csrfmiddlewaretoken" value="([^"]+)">\s*'
    r'<button type="submit">Log out</button>\s*</form>'
)


class LogOutTests(TestCase):
    """FB-36: the log out button. The admin site has its own button, which comes from Django."""

    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(username="maria", role=User.Role.DONOR)
        cls.charity = User.objects.create_user(username="samuel", role=User.Role.RECIPIENT)
        cls.admin = User.objects.create_user(username="staff", role=User.Role.ADMIN)
        cls.listing = Listing.objects.create(
            donor=cls.donor,
            title="Mixed vegetables",
            category=Listing.Category.FRUIT_VEG,
            quantity=12,
            unit=Listing.Unit.KG,
            location="12 High Street, Northtown NT1 2AB",
            collection_deadline=timezone.now() + timedelta(days=1),
        )

    def find_form(self, response):
        form = LOG_OUT_FORM.search(response.content.decode())
        self.assertIsNotNone(form, "this page has no log out button")
        return form

    def test_every_page_has_the_button_for_every_role(self):
        for user, page, status in [
            (self.donor, reverse("listings"), 200),
            (self.donor, reverse("create_listing"), 200),
            (self.charity, self.listing.get_absolute_url(), 200),
            (self.charity, reverse("admin:index"), 403),  # the page "You cannot open this page"
            (self.admin, reverse("admin:index"), 200),
        ]:
            with self.subTest(user=user.username, page=page):
                self.client.force_login(user)
                response = self.client.get(page)
                self.assertEqual(response.status_code, status)
                self.find_form(response)

    def test_there_is_no_button_before_the_login(self):
        self.assertNotContains(self.client.get(reverse("login")), "Log out")

    def test_the_button_logs_you_out_and_opens_the_login_page(self):
        food_list = reverse("listings")
        for user, page in [(self.donor, food_list), (self.admin, reverse("admin:index"))]:
            with self.subTest(user=user.username, page=page):
                # like a real browser, this client is refused without the token
                browser = Client(enforce_csrf_checks=True)
                browser.force_login(user)
                address, token = self.find_form(browser.get(page)).groups()
                response = browser.post(address, {"csrfmiddlewaretoken": token})
                self.assertRedirects(response, reverse("login"))
                self.assertRedirects(browser.get(food_list), f"{reverse('login')}?next={food_list}")

    def test_the_button_in_a_second_tab_opens_the_login_page_too(self):
        # you are logged out already, and the next login must not send you back to log out
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))

    def test_opening_the_address_does_not_log_you_out(self):
        # otherwise a link or a picture on another site could do it
        self.client.force_login(self.donor)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertEqual(self.client.get(reverse("listings")).status_code, 200)

    def test_the_browser_does_not_keep_the_pages(self):
        # otherwise the Back button still shows the last page after the log out
        self.client.force_login(self.donor)
        response = self.client.get(reverse("listings"))
        self.assertIn("no-store", response.headers.get("Cache-Control", ""))
