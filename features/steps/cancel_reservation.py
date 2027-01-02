from behave import then, when
from django.urls import reverse

from features.helpers import stop_the_clock
from reservations.models import Reservation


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
    context.reservation.refresh_from_db()
    context.test.assertEqual(context.reservation.status, Reservation.Status.CANCELLED)


@then("I see a message that the reservation is not active any more")
def see_that_it_is_not_active(context):
    context.test.assertContains(context.response, "This reservation is not active any more.")
