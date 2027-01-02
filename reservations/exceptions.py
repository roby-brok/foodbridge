class ReservationRefused(Exception):
    """A rule says no. The message is for the user, so the page shows it as it is."""

    message = ""

    def __init__(self, message=None):
        super().__init__(message or self.message)


class OnlyForCharities(ReservationRefused):
    message = "Only a charity can reserve food."


class CollectionTimeRefused(ReservationRefused):
    """The charity can choose another time, so it stays on the page."""


class FoodNotAvailable(ReservationRefused):
    """Nobody can reserve this food now, so the page sends the charity back to the food list."""

    message = "This food is no longer available."


class NotYourReservation(ReservationRefused):
    message = "Only the charity that reserved the food or an admin can cancel."


class ReservationNotActive(ReservationRefused):
    message = "This reservation is not active any more."


class OnlyForTheDonor(ReservationRefused):
    message = "Only the donor of this food can confirm the collection."


class CollectionNotConfirmed(ReservationRefused):
    message = "This food has no active reservation, so there is no collection to confirm."
