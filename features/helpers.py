"""What the steps of several features share."""

from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.contrib.auth import SESSION_KEY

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
    # every role sees the same status, so a scenario about the status does not say who is logged in
    if SESSION_KEY not in context.test.client.session:
        context.test.client.force_login(context.listing.donor)
    context.response = context.test.client.get(context.listing.get_absolute_url())


def stop_the_clock(context, clock):
    """The app sees this time until the end of the scenario."""
    stopped = patch("django.utils.timezone.now", return_value=at(clock))
    stopped.start()
    context.add_cleanup(stopped.stop)
