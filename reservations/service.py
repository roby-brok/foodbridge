from accounts.models import User
from listings.models import Listing

from .exceptions import CollectionTimeRefused, FoodNotAvailable, NotYourReservation, OnlyForCharities


class ReservationService:
    """The rules for reserving and cancelling. They know nothing about pages or the database (FB-07, FB-08).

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
