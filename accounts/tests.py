from django.contrib.auth import get_user_model
from django.test import TestCase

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
