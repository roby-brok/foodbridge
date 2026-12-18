from behave import then, when
from django.urls import reverse


@when("I open the admin login page")
def open_admin_login_page(context):
    context.response = context.test.client.get(reverse("admin:login"))


@then("I see the username and password fields")
def see_username_and_password_fields(context):
    # assertContains also checks that the page answered 200 OK
    context.test.assertContains(context.response, 'name="username"')
    context.test.assertContains(context.response, 'name="password"')
