from datetime import timedelta

from behave import given, then, when
from django.utils import timezone

from accounts.models import User
from listings.models import Listing

CATEGORIES = {label: value for value, label in Listing.Category.choices}


def search(context, **filters):
    context.response = context.test.client.get("/listings/", filters)


def titles_on_the_page(context):
    return ", ".join(listing.title for listing in context.response.context["listings"])


@given("this food is on offer:")
def food_on_offer(context):
    donor = User.objects.create_user(username="example-shop", role=User.Role.DONOR)
    for row in context.table:
        hours = int(row["deadline in"].split()[0])
        Listing.objects.create(
            donor=donor,
            title=row["title"],
            description=row["description"],
            category=CATEGORIES[row["category"]],
            quantity=5,
            unit=Listing.Unit.KG,
            location=row["location"],
            collection_deadline=timezone.now() + timedelta(hours=hours),
        )


@when("I open the food list")
def open_the_food_list(context):
    search(context)


@when('I search by {name} for "{value}"')
def search_by(context, name, value):
    # a person chooses "Bakery", the page sends "bakery"
    search(context, **{name: CATEGORIES[value] if name == "category" else value})


@when('I search for "{text}" near "{location}"')
def search_near(context, text, location):
    search(context, text=text, location=location)


@then('I see "{titles}" in this order')
@then('I see only "{titles}"')
def see_only(context, titles):
    context.test.assertEqual(titles_on_the_page(context), titles)
    for title in titles.split(", "):
        context.test.assertContains(context.response, title)


@then("I do not see that listing")
def do_not_see_that_listing(context):
    context.test.assertNotContains(context.response, f'href="{context.listing.get_absolute_url()}"')


@then("I see a message that no food matches")
def see_that_nothing_matches(context):
    context.test.assertContains(context.response, "No food matches your search.")


@then('the text filter still says "{text}"')
def text_filter_still_says(context, text):
    context.test.assertEqual(context.response.context["form"]["text"].value(), text)
