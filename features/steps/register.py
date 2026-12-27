import re

from behave import given, then, when

from accounts.models import User

PAGE = "/register/"


def register(context, **changes):
    data = {
        "username": "samuel",
        "organisation": "Northtown Food Bank",
        "email": "samuel@example.com",
        "role": User.Role.RECIPIENT,
        "password1": "a-long-test-password",
        "password2": "a-long-test-password",
    }
    context.response = context.test.client.post(PAGE, {**data, **changes})


@given("I am on the registration page")
def on_the_registration_page(context):
    context.response = context.test.client.get(PAGE)
    context.test.assertEqual(context.response.status_code, 200)


@when('I register with a username, organisation, email, password and the role "{role}"')
@when('I send the registration form with the role "{role}"')
def register_with_role(context, role):
    register(context, role=User.Role[role.upper()])


@when("I register without an organisation")
def register_without_an_organisation(context):
    register(context, organisation="")


@then('my account is created with the role "{role}"')
def account_is_created(context, role):
    context.test.assertEqual(User.objects.get().get_role_display(), role)


@then('the role "{role}" is not offered')
def role_is_not_offered(context, role):
    offered = re.findall(r"<option[^>]*>([^<]+)</option>", context.response.content.decode())
    context.test.assertIn("Donor", offered)  # so that a page without the list cannot pass
    context.test.assertNotIn(role, offered)


@then("no account is created")
def no_account_is_created(context):
    # 200: the form is shown again, so this is not a missing page
    context.test.assertEqual(context.response.status_code, 200)
    context.test.assertFalse(User.objects.exists())


@then("I see a message that organisation is required")
def see_message_about_the_organisation(context):
    context.test.assertFormError(context.response.context["form"], "organisation", "This field is required.")
