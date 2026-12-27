from django.conf import settings
from django.contrib.auth import SESSION_KEY
from django.shortcuts import resolve_url
from django.test import TestCase
from django.urls import reverse

from accounts.models import User

PAGE = "/register/"


class RegistrationTests(TestCase):
    FILLED_IN = {
        "username": "maria",
        "organisation": "Example Supermarket",
        "email": "maria@example.com",
        "role": "donor",
        "password1": "a-long-test-password",
        "password2": "a-long-test-password",
    }

    def register(self, **changes):
        return self.client.post(PAGE, {**self.FILLED_IN, **changes})

    def test_the_login_page_leads_to_the_registration_page(self):
        self.assertContains(self.client.get(reverse("login")), f'href="{PAGE}"')
        self.assertEqual(self.client.get(PAGE).status_code, 200)

    def test_the_account_has_what_was_filled_in(self):
        self.register()
        account = User.objects.values("username", "organisation", "email", "role").get()
        self.assertEqual(account, {name: self.FILLED_IN[name] for name in account})

    def test_the_password_is_stored_hashed(self):
        self.register()
        user = User.objects.get()
        self.assertNotIn(self.FILLED_IN["password1"], user.password)
        self.assertTrue(user.check_password(self.FILLED_IN["password1"]))

    def test_after_registering_you_are_logged_in(self):
        self.assertRedirects(self.register(), resolve_url(settings.LOGIN_REDIRECT_URL))
        self.assertEqual(self.client.session[SESSION_KEY], str(User.objects.get().pk))

    def test_the_roles_to_choose_from_are_donor_and_recipient(self):
        roles = self.client.get(PAGE).context["form"].fields["role"].choices
        self.assertEqual([label for value, label in roles if value], ["Donor", "Recipient"])

    def test_every_field_is_required(self):
        for field in self.FILLED_IN:
            with self.subTest(field=field):
                response = self.register(**{field: ""})
                self.assertFormError(response.context["form"], field, "This field is required.")
                self.assertFalse(User.objects.exists())

    def test_a_forged_request_cannot_make_an_admin_or_staff(self):
        self.assertIn("role", self.register(role="admin").context["form"].errors)
        self.assertFalse(User.objects.exists())
        self.register(is_staff="on", is_superuser="on")
        user = User.objects.get()
        self.assertFalse(user.is_staff or user.is_superuser)

    def test_a_username_can_be_used_only_once(self):
        User.objects.create_user(username="maria", role=User.Role.DONOR)
        # capital letters do not make it another username
        response = self.register(username="Maria")
        self.assertFormError(response.context["form"], "username", "A user with that username already exists.")
        self.assertEqual(User.objects.count(), 1)
