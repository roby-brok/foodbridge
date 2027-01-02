from accounts.models import User
from listings.models import Listing

from .exceptions import (
    CollectionNotConfirmed,
    CollectionTimeRefused,
    FoodNotAvailable,
    NotYourReservation,
    OnlyForCharities,
    OnlyForTheDonor,
)


class ReservationService:
    """The rules for reserving, cancelling and confirming a collection (FB-07, FB-08, FB-14).

    They know nothing about pages or the database.

    The repository and the clock come from outside, so a test can use a fake one.
    """

    def __init__(self, repository, clock):
        self.repository = repository
        self.clock = clock

    def reserve(self, listing, user, collection_time):
        if user.role != User.Role.RECIPIENT:
            raise OnlyForCharities
        self.check_food(listing, user)
        if collection_time <= self.clock():
            raise CollectionTimeRefused("The collection time must be in the future.")
        if collection_time >= listing.collection_deadline:
            raise CollectionTimeRefused("The collection time must be before the deadline.")
        return self.repository.add(listing, user, collection_time)

    def check_food(self, listing, user):
        """The one place that says if this user can still reserve this food.

        Above the last check, FB-11 adds its check for expired food and FB-12 its check for reserved food.
        Each raises its own kind of FoodNotAvailable, and the page then shows that message.
        """
        if listing.status != Listing.Status.AVAILABLE:
            raise FoodNotAvailable

    def cancel(self, reservation, user):
        if not reservation.can_be_cancelled_by(user):
            raise NotYourReservation
        is_late = reservation.listing.collection_deadline <= self.clock()
        self.repository.cancel(reservation, Listing.Status.EXPIRED if is_late else Listing.Status.AVAILABLE)

    def confirm_collection(self, listing, user):
        """The donor says that the charity has picked up the food (FB-14)."""
        if not listing.can_be_confirmed_by(user):
            raise OnlyForTheDonor
        reservation = self.repository.active_for(listing)
        if not reservation:
            raise CollectionNotConfirmed
        if listing.collection_deadline <= self.clock():
            raise CollectionNotConfirmed("The deadline has passed, so this collection cannot be confirmed.")
        self.repository.collect(reservation)
