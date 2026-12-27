import re

from behave import then, when
from django.urls import reverse


@when("I open the home page")
def open_home_page(context):
    context.response = context.test.client.get(reverse("home"), follow=True)


@when("I open the login page")
def open_login_page(context):
    context.response = context.test.client.get(reverse("login"))


@then("the first link goes to the main part of the page")
def first_link_skips_the_menu(context):
    first_link = re.search(r'<a [^>]*href="([^"]+)"', context.response.content.decode())
    context.test.assertIsNotNone(first_link, "this page has no links")
    context.test.assertEqual(first_link[1], "#content")
    context.test.assertContains(context.response, '<main id="content">')


@then("every field has a label")
def every_field_has_a_label(context):
    html = context.response.content.decode()
    fields = [tag for tag in re.findall(r"<(?:input|select|textarea)\b[^>]*>", html) if 'type="hidden"' not in tag]
    context.test.assertTrue(fields, "this page has no fields")
    for field in fields:
        field_id = re.search(r' id="([^"]+)"', field)
        context.test.assertIsNotNone(field_id, field)
        context.test.assertContains(context.response, f'<label for="{field_id[1]}">')
