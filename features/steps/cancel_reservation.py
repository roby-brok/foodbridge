from behave import given, then, when
from django.urls import reverse

from accounts.models import User
from features.helpers import stop_the_clock
from reservations.models import Reservation


def saved_status(context):
    context.reservation.refresh_from_db()
    return context.reservation.status


@given("I am logged in as another charity")
def logged_in_as_another_charity(context):
    context.test.client.force_login(User.objects.create_user(username="other", role=User.Role.RECIPIENT))


@given("I am logged in as the donor of the food")
def logged_in_as_the_donor(context):
    context.test.client.force_login(context.listing.donor)


@when("I cancel my reservation")
@when("I cancel the reservation of the charity")
def cancel(context):
    page = reverse("cancel_reservation", args=[context.reservation.pk])
    context.response = context.test.client.post(page, follow=True)


@when("I cancel my reservation at {clock}")
def cancel_at(context, clock):
    stop_the_clock(context, clock)
    cancel(context)


@then("my reservation is cancelled")
@then("the reservation of the charity is cancelled")
def reservation_is_cancelled(context):
    context.test.assertEqual(saved_status(context), Reservation.Status.CANCELLED)


@then("the reservation of the charity is still active")
def reservation_is_still_active(context):
    context.test.assertEqual(saved_status(context), Reservation.Status.ACTIVE)


@then("I see a message that the reservation is not active any more")
def see_that_it_is_not_active(context):
    context.test.assertContains(context.response, "This reservation is not active any more.")
