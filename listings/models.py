from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Listing(models.Model):
    """Surplus food offered by a donor. The fields follow docs/erd.md."""

    class Category(models.TextChoices):
        BAKERY = "bakery", "Bakery"
        FRUIT_VEG = "fruit_veg", "Fruit and veg"
        DAIRY = "dairy", "Dairy"
        MEAT_FISH = "meat_fish", "Meat and fish"
        PREPARED = "prepared", "Prepared meals"
        DRY = "dry", "Dry food"
        OTHER = "other", "Other"

    class Unit(models.TextChoices):
        KG = "kg", "kg"
        ITEMS = "items", "items"
        BOXES = "boxes", "boxes"
        PORTIONS = "portions", "portions"

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        COLLECTED = "collected", "Collected"
        EXPIRED = "expired", "Expired"

    # PROTECT, not CASCADE: nothing is deleted, the admin report needs the history
    donor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="listings")
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1, "The quantity must be above 0.")])
    unit = models.CharField(max_length=10, choices=Unit.choices)
    location = models.CharField(max_length=200, help_text="Street, town and postcode")
    collection_deadline = models.DateTimeField(help_text="Last time to collect the food, UK time")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.AVAILABLE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["collection_deadline"]
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="listing_quantity_above_zero"),
            models.CheckConstraint(
                condition=models.Q(status__in=["available", "reserved", "collected", "expired"]),
                name="listing_status_is_known",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.quantity} {self.unit})"

    def get_absolute_url(self):
        return reverse("listing", args=[self.pk])

    @property
    def current_status(self):
        """The status to show to people: Expired as soon as the deadline passes (FB-05).

        The saved status can be behind until the FB-11 command runs.
        """
        is_open = self.status in (self.Status.AVAILABLE, self.Status.RESERVED)
        if is_open and self.collection_deadline <= timezone.now():
            return self.Status.EXPIRED
        return self.Status(self.status)

    def can_be_confirmed_by(self, user):
        """Only the donor of the food or an admin confirms its collection (FB-14)."""
        return user.role == user.Role.ADMIN or user.pk == self.donor_id

    def clean(self):
        # only new listings: an old one may have passed its deadline already (FB-05, FB-11)
        if not self._state.adding:
            return
        if self.donor_id and self.donor.role != self.donor.Role.DONOR:
            raise ValidationError("Only a donor can offer food.")
        if self.collection_deadline and self.collection_deadline <= timezone.now():
            raise ValidationError({"collection_deadline": "The collection deadline must be in the future."})
