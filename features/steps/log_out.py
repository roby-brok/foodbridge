from behave import given, then, when
from django.urls import reverse


@when("I open the food list, the listing, the listing form and the admin site")
def open_the_pages(context):
    pages = [
        reverse("listings"),
        context.listing.get_absolute_url(),
        reverse("create_listing"),
        reverse("admin:index"),
    ]
    context.responses = {page: context.test.client.get(page) for page in pages}


@given("I have logged out")
@when("I press the log out button")
def press_log_out(context):
    context.response = context.test.client.post(reverse("logout"))


@then("every one of them has a log out button")
def every_page_has_the_button(context):
    button = '<button type="submit">Log out</button>'
    for page, response in context.responses.items():
        context.test.assertContains(response, button, html=True, msg_prefix=page)


@then("I see the login page")
def see_the_login_page(context):
    # assertRedirects also opens the page
    context.test.assertRedirects(context.response, reverse("login"))
