from datetime import timedelta

from behave import given, then, when
from django.utils import timezone

from accounts.models import User
from listings.models import Listing

PAGE = "/listings/create/"
# the card says "deadline", the field has a longer name
FIELDS = {"deadline": "collection_deadline"}


def create_listing(context, **changes):
    deadline = timezone.localtime() + timedelta(days=1)
    data = {
        "title": "Mixed vegetables",
        "category": "fruit_veg",
        "quantity": "12",
        "unit": "kg",
        "location": "12 High Street, Northtown NT1 2AB",
        "collection_deadline": deadline.strftime("%Y-%m-%dT%H:%M"),
    }
    context.response = context.test.client.post(PAGE, {**data, **changes})


@given("I am logged in as a donor")
def logged_in_as_donor(context):
    context.test.client.force_login(User.objects.create_user(username="maria", role=User.Role.DONOR))


@given("I am logged in as a recipient")
def logged_in_as_recipient(context):
    context.test.client.force_login(User.objects.create_user(username="samuel", role=User.Role.RECIPIENT))


@when("I create a listing with a category, quantity, location and a deadline tomorrow")
def create_valid_listing(context):
    create_listing(context)


@when('I create a listing without "{field}"')
def create_listing_without(context, field):
    create_listing(context, **{FIELDS.get(field, field): ""})


@when("I create a listing with quantity {quantity}")
def create_listing_with_quantity(context, quantity):
    create_listing(context, quantity=quantity)


@when("I create a listing with a deadline one hour ago")
def create_listing_too_late(context):
    an_hour_ago = timezone.localtime() - timedelta(hours=1)
    create_listing(context, collection_deadline=an_hour_ago.strftime("%Y-%m-%dT%H:%M"))


@when("I open the create listing page")
def open_create_listing_page(context):
    context.response = context.test.client.get(PAGE)


@then('the listing is saved as "{status}"')
def listing_is_saved(context, status):
    context.test.assertEqual(Listing.objects.get().get_status_display(), status)


@then("another logged-in user can see it")
def another_user_sees_it(context):
    context.test.client.force_login(User.objects.create_user(username="samuel", role=User.Role.RECIPIENT))
    context.test.assertContains(context.test.client.get("/listings/"), "Mixed vegetables")


@then("the listing is not saved")
def listing_is_not_saved(context):
    # 200: the form is shown again, so this is not a missing page or a 403
    context.test.assertEqual(context.response.status_code, 200)
    context.test.assertFalse(Listing.objects.exists())


@then('I see a message about "{field}"')
def see_message_about(context, field):
    context.test.assertFormError(context.response.context["form"], FIELDS.get(field, field), "This field is required.")


@then("I see a message that the deadline must be in the future")
def see_message_about_the_past(context):
    context.test.assertContains(context.response, "The collection deadline must be in the future.")
