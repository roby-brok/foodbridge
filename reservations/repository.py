from abc import ABC, abstractmethod

from django.db import transaction
from django.utils import timezone

from listings.models import Listing

from .exceptions import FoodNotAvailable
from .models import Reservation


class ReservationRepository(ABC):
    """What the rules in service.py need to read and save. They do not know where it is kept."""

    @abstractmethod
    def add(self, listing, recipient, collection_time):
        """Save an active reservation and make the listing Reserved, both or nothing.

        Raises FoodNotAvailable if the listing has changed since it was read.
        """

    @abstractmethod
    def active_for(self, listing):
        """The active reservation of a listing, or None."""

    @abstractmethod
    def active_of(self, recipient):
        """The active reservations of a charity, the nearest collection first."""


class DatabaseReservations(ReservationRepository):
    @transaction.atomic
    def add(self, listing, recipient, collection_time):
        # the database looks at the status again while it changes it, so a page that was open too long cannot win
        changed = Listing.objects.filter(pk=listing.pk, status=Listing.Status.AVAILABLE).update(
            status=Listing.Status.RESERVED, updated_at=timezone.now()
        )
        if not changed:
            raise FoodNotAvailable
        reservation = Reservation.objects.create(
            listing=listing, recipient=recipient, collection_time=collection_time
        )
        listing.status = Listing.Status.RESERVED
        return reservation

    def active_for(self, listing):
        return listing.reservations.filter(status=Reservation.Status.ACTIVE).select_related("recipient").first()

    def active_of(self, recipient):
        return recipient.reservations.filter(status=Reservation.Status.ACTIVE).select_related("listing")
