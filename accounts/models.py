from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import UserManager as DjangoUserManager
from django.db import models


class UserManager(DjangoUserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        # a superuser is FoodBridge staff, so it always gets the admin role
        extra_fields.setdefault("role", User.Role.ADMIN)
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        DONOR = "donor", "Donor"
        RECIPIENT = "recipient", "Recipient"
        ADMIN = "admin", "Admin"

    role = models.CharField(max_length=10, choices=Role.choices)
    # empty only for FoodBridge staff, registration (FB-01) makes it required
    organisation = models.CharField(max_length=150, blank=True)

    objects = UserManager()

    def __str__(self):
        return self.username
