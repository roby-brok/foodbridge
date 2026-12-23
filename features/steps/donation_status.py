from datetime import datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

from behave import given, then, when
from django.utils import timezone

from accounts.models import User
from listings.models import Listing


def at(clock):
    """A time like "18:00" on the day of these scenarios, in UK time."""
    return datetime.strptime(f"2026-12-22 {clock}", "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("Europe/London"))


def make_listing(status, deadline):
    donor = User.objects.create_user(username="maria", role=User.Role.DONOR, organisation="Example Supermarket")
    return Listing.objects.create(
        donor=donor,
        title="Mixed vegetables",
        category=Listing.Category.FRUIT_VEG,
        quantity=12,
        unit=Listing.Unit.KG,
        location="12 High Street, Northtown NT1 2AB",
        collection_deadline=deadline,
        status=Listing.Status[status.upper()],
    )


def open_listing(context):
    context.test.client.force_login(context.listing.donor)
    context.response = context.test.client.get(f"/listings/{context.listing.pk}/")


@given('a listing with the status "{status}"')
def listing_with_status(context, status):
    context.listing = make_listing(status, timezone.now() + timedelta(days=1))


@given('a "{status}" listing with a deadline at {clock}')
@given('an "{status}" listing with a deadline at {clock}')
def listing_with_deadline(context, status, clock):
    context.listing = make_listing(status, at(clock))


@when("I open the listing")
def open_the_listing(context):
    open_listing(context)


@when("the time is {clock}")
def the_time_is(context, clock):
    with patch("django.utils.timezone.now", return_value=at(clock)):
        open_listing(context)


@then('I see the text "{status}"')
@then('the listing shows "{status}"')
def the_page_shows_the_status(context, status):
    # the status box, so that the same word elsewhere on the page does not count
    context.test.assertContains(context.response, f'<span class="status">{status}</span>', count=1, html=True)
