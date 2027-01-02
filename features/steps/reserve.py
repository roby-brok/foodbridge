from datetime import timedelta

from behave import given, then, when
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from features.helpers import at, make_listing, open_listing
from reservations.models import Reservation


def reserve_page(context):
    return reverse("reserve", args=[context.listing.pk])


def reserve(context, collection_time):
    data = {"collection_time": timezone.localtime(collection_time).strftime("%Y-%m-%dT%H:%M")}
    context.response = context.test.client.post(reserve_page(context), data, follow=True)


def reserved_listing(context, charity, deadline=None):
    """A listing that the charity has reserved already, for a scenario about what happens next."""
    context.listing = make_listing("Reserved", deadline or timezone.now() + timedelta(days=1))
    context.charity = charity
    context.reservation = Reservation.objects.create(
        listing=context.listing,
        recipient=charity,
        collection_time=context.listing.collection_deadline - timedelta(hours=1),
    )


@given("the reservations switch is off")
def switch_is_off(context):
    switch = override_settings(RESERVATIONS_ON=False)
    switch.enable()
    context.add_cleanup(switch.disable)


@given("I have reserved a listing")
def i_have_reserved(context):
    reserved_listing(context, User.objects.get(role=User.Role.RECIPIENT))


@given("I have reserved a listing with a deadline at {clock}")
def i_have_reserved_until(context, clock):
    reserved_listing(context, User.objects.get(role=User.Role.RECIPIENT), at(clock))


@given("a listing that a charity has reserved")
def a_charity_has_reserved(context):
    reserved_listing(
        context,
        User.objects.create_user(username="samuel", role=User.Role.RECIPIENT, organisation="Example Food Bank"),
    )


@when("I reserve it with the collection time {clock}")
def reserve_for(context, clock):
    reserve(context, at(clock))


@when("I open the reserve page")
def open_the_reserve_page(context):
    context.response = context.test.client.get(reserve_page(context))


@when("{person} opens the listing")
def person_opens_the_listing(context, person):
    people = {
        "the donor of the food": lambda: context.listing.donor,
        "that charity": lambda: context.charity,
        "an admin": lambda: User.objects.create_user(username="ada", role=User.Role.ADMIN),
        "another charity": lambda: User.objects.create_user(username="other", role=User.Role.RECIPIENT),
        "another donor": lambda: User.objects.create_user(username="other", role=User.Role.DONOR),
    }
    context.test.client.force_login(people[person]())
    open_listing(context)


@then("my reservation is active for {clock}")
def reservation_is_active(context, clock):
    reservation = Reservation.objects.get()
    context.test.assertEqual(reservation.status, Reservation.Status.ACTIVE)
    context.test.assertEqual(reservation.collection_time, at(clock))


@then("the reservation is saved")
def reservation_is_saved(context):
    context.test.assertEqual(Reservation.objects.count(), 1)


@then("the reservation is refused")
def reservation_is_refused(context):
    # 200: a message on a page, so this is not a missing page or a 403
    context.test.assertEqual(context.response.status_code, 200)
    context.test.assertFalse(Reservation.objects.exists())


@then('I see the message "{message}"')
def see_the_message(context, message):
    context.test.assertContains(context.response, message)


@then("the page opens")
def the_page_opens(context):
    context.test.assertEqual(context.response.status_code, 200)


@then("I cannot save a reservation")
def cannot_save_a_reservation(context):
    reserve(context, timezone.now() + timedelta(hours=2))
    reservation_is_refused(context)
    see_the_message(context, "Only a charity can reserve food.")


@then('I see the listing under "Your reservations"')
def listing_is_under_your_reservations(context):
    context.test.assertContains(context.response, "Your reservations")
    context.test.assertEqual(list(context.response.context["reservations"]), [context.reservation])
    context.test.assertContains(context.response, context.listing.title, count=1)


@then("I do not see it in the food on offer")
def listing_is_not_on_offer(context):
    context.test.assertNotIn(context.listing, context.response.context["listings"])


@then("the name of the charity is shown")
def charity_is_shown(context):
    context.test.assertContains(context.response, "Example Food Bank")


@then("the name of the charity is not shown")
def charity_is_not_shown(context):
    context.test.assertContains(context.response, "Reserved")
    context.test.assertNotContains(context.response, "Example Food Bank")


@then("I do not see a Reserve button")
def no_reserve_button(context):
    # the same food for the same charity does have the button when the switch is on
    context.test.assertNotContains(context.response, reserve_page(context))
    with override_settings(RESERVATIONS_ON=True):
        open_listing(context)
    context.test.assertContains(context.response, reserve_page(context))


@then("the reserve page gives a 404 response")
def reserve_page_is_missing(context):
    open_the_reserve_page(context)
    context.test.assertEqual(context.response.status_code, 404)
