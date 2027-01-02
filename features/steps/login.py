from behave import given, then, when
from django.contrib.auth import SESSION_KEY
from django.urls import reverse

from accounts.models import User

# The donor and recipient pages exist only in the tests, the admin page is the real admin site.
PAGES = {"Donor": "/test/donor/", "Recipient": "/test/recipient/", "Admin": "/admin/"}


def open_page(context, name):
    with context.test.settings(ROOT_URLCONF="accounts.pages_for_tests"):
        return context.test.client.get(PAGES[name])


@given("I am not logged in")
@then("I am not logged in")
def not_logged_in(context):
    context.test.assertNotIn(SESSION_KEY, context.test.client.session)


@given('I am logged in as a "{role}"')
@given('I am logged in as an "{role}"')
def logged_in_as(context, role):
    # force_login needs no password, and hashing one is slow
    # each role has its own username, so that a scenario can change the user
    context.test.client.force_login(User.objects.create_user(username=role.lower(), role=User.Role[role.upper()]))


@given("a registered user")
def registered_user(context):
    context.user = User.objects.create_user(
        username="maria", password="a-long-test-password", role=User.Role.DONOR
    )


@when("I open a page that needs an account")
def open_page_that_needs_an_account(context):
    context.page = reverse("home")
    context.response = context.test.client.get(context.page)


@when('I open a page for "{name}"')
def open_page_for(context, name):
    context.response = open_page(context, name)


@when("I open a donor page, a recipient page and an admin page")
def open_every_page(context):
    context.responses = {name: open_page(context, name) for name in PAGES}


@when("I log in with the wrong password")
def log_in_with_the_wrong_password(context):
    context.response = context.test.client.post(
        reverse("login"), {"username": context.user.username, "password": "not-the-password"}
    )


@then("I am sent to the login page")
def sent_to_login(context):
    context.test.assertRedirects(context.response, f"{reverse('login')}?next={context.page}")


@then("I get a 403 response")
def get_a_403(context):
    context.test.assertEqual(context.response.status_code, 403)


@then("every page opens")
def every_page_opens(context):
    for name, response in context.responses.items():
        context.test.assertEqual(response.status_code, 200, f"the {name} page did not open")


@then("I see a clear message")
def see_a_clear_message(context):
    context.test.assertContains(context.response, "Wrong username or password. Please try again.")
