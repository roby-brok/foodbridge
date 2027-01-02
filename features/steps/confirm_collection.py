from datetime import timedelta

from behave import given, then, when
from django.urls import reverse

from accounts.models import User
from features.helpers import at, make_listing, stop_the_clock
from listings.models import Listing
from reservations.models import Reservation


@given("a listing that a charity has reserved, with a deadline at {clock}")
def a_charity_has_reserved_until(context, clock):
    context.listing = make_listing("Reserved", at(clock))
    context.charity = User.objects.create_user(username="samuel", role=User.Role.RECIPIENT)
    context.reservation = Reservation.objects.create(
        listing=context.listing, recipient=context.charity, collection_time=at(clock) - timedelta(hours=1)
    )


@given("I am logged in as the donor of the food")
def logged_in_as_the_donor_of_the_food(context):
    context.test.client.force_login(context.listing.donor)


@given("I am logged in as that charity")
def logged_in_as_that_charity(context):
    context.test.client.force_login(context.charity)


@given("I am logged in as another charity")
def logged_in_as_another_charity(context):
    context.test.client.force_login(User.objects.create_user(username="other", role=User.Role.RECIPIENT))


@given("I am logged in as another donor")
def logged_in_as_another_donor(context):
    context.test.client.force_login(User.objects.create_user(username="other", role=User.Role.DONOR))


@when("I confirm the collection")
def confirm_the_collection(context):
    page = reverse("confirm_collection", args=[context.listing.pk])
    context.response = context.test.client.post(page, follow=True)


@when("I confirm the collection at {clock}")
def confirm_the_collection_at(context, clock):
    stop_the_clock(context, clock)
    confirm_the_collection(context)


@then("the reservation of the charity is collected")
def reservation_is_collected(context):
    context.reservation.refresh_from_db()
    context.test.assertEqual(context.reservation.status, Reservation.Status.COLLECTED)


@then("the reservation of the charity is still active")
def reservation_is_still_active(context):
    context.reservation.refresh_from_db()
    context.test.assertEqual(context.reservation.status, Reservation.Status.ACTIVE)
    context.listing.refresh_from_db()
    context.test.assertEqual(context.listing.status, Listing.Status.RESERVED)
