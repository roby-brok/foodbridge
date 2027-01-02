from datetime import timedelta

from behave import given, then, when
from django.utils import timezone

from features.helpers import at, make_listing, open_listing, stop_the_clock


@given('a listing with the status "{status}"')
def listing_with_status(context, status):
    context.listing = make_listing(status, timezone.now() + timedelta(days=1))


@given('a "{status}" listing with a deadline at {clock}')
@given('an "{status}" listing with a deadline at {clock}')
def listing_with_deadline(context, status, clock):
    context.listing = make_listing(status, at(clock))


@given("the time is {clock}")
def the_time_is_now(context, clock):
    stop_the_clock(context, clock)


@when("I open the listing")
def open_the_listing(context):
    open_listing(context)


@when("the time is {clock}")
def the_time_is(context, clock):
    stop_the_clock(context, clock)
    open_listing(context)


@then('I see the text "{status}"')
@then('the listing shows "{status}"')
def the_page_shows_the_status(context, status):
    # the status box, so that the same word elsewhere on the page does not count
    context.test.assertContains(context.response, f'<span class="status">{status}</span>', count=1, html=True)
