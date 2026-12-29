from urllib.parse import urlencode

from django.contrib.auth import SESSION_KEY, get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class UserModelTests(TestCase):
    def test_project_uses_our_user_model(self):
        self.assertIs(get_user_model(), User)

    def test_the_three_roles(self):
        self.assertEqual(set(User.Role.values), {"donor", "recipient", "admin"})

    def test_user_keeps_role_and_organisation(self):
        user = User.objects.create_user(
            username="harrow-market",
            password="a-long-test-password",
            role=User.Role.DONOR,
            organisation="Harrow Fresh Market",
        )
        user.refresh_from_db()
        self.assertEqual(user.role, User.Role.DONOR)
        self.assertEqual(user.organisation, "Harrow Fresh Market")

    def test_superuser_gets_the_admin_role(self):
        # superusers are FoodBridge staff, so they must be admins
        admin = User.objects.create_superuser(username="staff", password="a-long-test-password")
        self.assertEqual(admin.role, User.Role.ADMIN)


class LoginTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.maria = User.objects.create_user(
            username="maria", password="a-long-test-password", role=User.Role.DONOR
        )

    def log_in(self, page="/login/", username="maria", password="a-long-test-password", **options):
        return self.client.post(page, {"username": username, "password": password}, **options)

    def test_anyone_can_open_the_login_page(self):
        response = self.client.get(reverse("login"))
        self.assertContains(response, 'name="username"')
        self.assertContains(response, 'name="password"')

    def test_the_right_password_logs_in_and_opens_the_food_list(self):
        self.assertRedirects(self.log_in(), reverse("listings"))
        self.assertEqual(self.client.session[SESSION_KEY], str(self.maria.pk))

    def test_who_starts_at_the_front_page_gets_the_food_list_too(self):
        login_page = self.client.get("/").url
        self.assertRedirects(self.log_in(page=login_page, follow=True), reverse("listings"))

    def test_after_the_login_you_get_the_page_you_asked_for(self):
        # without the "?from=email" we could not tell it from the normal page after the login
        asked_for = reverse("listings") + "?from=email"
        sent_to = self.client.get(asked_for)
        self.assertRedirects(sent_to, f"{reverse('login')}?{urlencode({'next': asked_for})}")
        self.assertRedirects(self.log_in(page=sent_to.url), asked_for)

    def test_the_login_does_not_send_you_to_another_site(self):
        response = self.log_in(page="/login/?next=https://example.com/")
        self.assertRedirects(response, reverse("listings"))

    def test_a_wrong_login_does_not_say_which_part_was_wrong(self):
        for username, password in [("maria", "not-the-password"), ("nobody", "a-long-test-password")]:
            with self.subTest(username=username):
                response = self.log_in(username=username, password=password)
                self.assertContains(response, "Wrong username or password. Please try again.")
                self.assertNotIn(SESSION_KEY, self.client.session)


class RoleAccessTests(TestCase):
    """Who can open what. The donor and recipient pages exist only in these tests."""

    PAGES = {User.Role.DONOR: "/test/donor/", User.Role.RECIPIENT: "/test/recipient/", User.Role.ADMIN: "/admin/"}

    @classmethod
    def setUpTestData(cls):
        # force_login needs no password, and hashing one is slow
        cls.users = {role: User.objects.create_user(username=role.value, role=role) for role in User.Role}

    def setUp(self):
        self.enterContext(self.settings(ROOT_URLCONF="accounts.pages_for_tests"))

    def test_a_page_opens_for_its_own_role_and_for_admins_only(self):
        for role, user in self.users.items():
            self.client.force_login(user)
            for page_role, page in self.PAGES.items():
                expected = 200 if role in (page_role, User.Role.ADMIN) else 403
                with self.subTest(role=role.label, page=page_role.label):
                    self.assertEqual(self.client.get(page).status_code, expected)

    def test_an_anonymous_user_is_sent_to_login_from_every_page(self):
        for page in ("/test/donor/", "/test/recipient/"):
            with self.subTest(page=page):
                self.assertRedirects(self.client.get(page), f"{reverse('login')}?next={page}")
        # the admin site keeps its own login page
        self.assertRedirects(self.client.get("/admin/"), f"{reverse('admin:login')}?next=/admin/")

    def test_a_user_without_a_role_gets_403(self):
        self.client.force_login(User.objects.create_user(username="norole"))
        for page in self.PAGES.values():
            with self.subTest(page=page):
                self.assertEqual(self.client.get(page).status_code, 403)

    def test_the_staff_box_does_not_open_the_admin_site_for_a_donor(self):
        # the role decides, not the "staff status" box in the admin site
        donor = self.users[User.Role.DONOR]
        donor.is_staff = True
        donor.save()
        self.client.force_login(donor)
        self.assertEqual(self.client.get("/admin/").status_code, 403)
