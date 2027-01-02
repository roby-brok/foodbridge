from django.conf import settings
from django.db import models

from listings.models import Listing


class Reservation(models.Model):
    """A charity's promise to collect one whole listing. The fields follow docs/erd.md."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        CANCELLED = "cancelled", "Cancelled"
        COLLECTED = "collected", "Collected"

    # PROTECT, not CASCADE: nothing is deleted, the admin report needs the history
    listing = models.ForeignKey(Listing, on_delete=models.PROTECT, related_name="reservations")
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reservations")
    collection_time = models.DateTimeField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["collection_time"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=["active", "cancelled", "collected"]),
                name="reservation_status_is_known",
            ),
        ]

    def __str__(self):
        return f"{self.listing.title} for {self.recipient}"

    def can_be_seen_by(self, user):
        """Other charities and donors only see that the food is reserved, not by whom (FB-07)."""
        return user.role == user.Role.ADMIN or user.pk in (self.recipient_id, self.listing.donor_id)

    def can_be_cancelled_by(self, user):
        """Not by the donor: a donor asks an admin (FB-08)."""
        return user.role == user.Role.ADMIN or user.pk == self.recipient_id
