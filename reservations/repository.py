from abc import ABC, abstractmethod

from django.db import transaction
from django.utils import timezone

from listings.models import Listing

from .exceptions import CollectionNotConfirmed, FoodNotAvailable, ReservationNotActive
from .models import Reservation


class ReservationRepository(ABC):
    """What the rules in service.py need to read and save. They do not know where it is kept."""

    @abstractmethod
    def add(self, listing, recipient, collection_time):
        """Save an active reservation and make the listing Reserved, both or nothing.

        Raises FoodNotAvailable if the listing has changed since it was read.
        """

    @abstractmethod
    def cancel(self, reservation, listing_status):
        """Cancel an active reservation and give its listing the new status, both or nothing.

        Raises ReservationNotActive if somebody else was faster.
        """

    @abstractmethod
    def active_for(self, listing):
        """The active reservation of a listing, or None."""

    @abstractmethod
    def active_of(self, recipient):
        """The active reservations of a charity, the nearest collection first."""

    @abstractmethod
    def collect(self, reservation):
        """Make the reservation and its listing Collected, both or nothing.

        Raises CollectionNotConfirmed if the reservation is not active any more.
        """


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

    @transaction.atomic
    def cancel(self, reservation, listing_status):
        now = timezone.now()
        # the first one to save wins, for example against the expiry command of FB-11
        changed = Reservation.objects.filter(pk=reservation.pk, status=Reservation.Status.ACTIVE).update(
            status=Reservation.Status.CANCELLED, updated_at=now
        )
        if not changed:
            raise ReservationNotActive
        Listing.objects.filter(pk=reservation.listing_id).update(status=listing_status, updated_at=now)
        reservation.status = Reservation.Status.CANCELLED
        reservation.listing.status = listing_status

    def active_for(self, listing):
        return listing.reservations.filter(status=Reservation.Status.ACTIVE).select_related("recipient").first()

    def active_of(self, recipient):
        return recipient.reservations.filter(status=Reservation.Status.ACTIVE).select_related("listing")

    @transaction.atomic
    def collect(self, reservation):
        # as in add: the database looks at both statuses again while it changes them
        now = timezone.now()
        changed = Reservation.objects.filter(pk=reservation.pk, status=Reservation.Status.ACTIVE).update(
            status=Reservation.Status.COLLECTED, updated_at=now
        ) and Listing.objects.filter(pk=reservation.listing_id, status=Listing.Status.RESERVED).update(
            status=Listing.Status.COLLECTED, updated_at=now
        )
        if not changed:
            raise CollectionNotConfirmed
        reservation.status = Reservation.Status.COLLECTED
        reservation.listing.status = Listing.Status.COLLECTED
