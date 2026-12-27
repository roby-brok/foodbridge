import re
from pathlib import Path

from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from accounts.models import User


class BasePageTests(TestCase):
    """What every page gets from templates/base.html."""

    def log_in(self):
        self.client.force_login(User.objects.create_user(username="maria", role=User.Role.DONOR))

    def test_the_page_uses_our_stylesheet(self):
        self.assertContains(self.client.get(reverse("login")), 'href="/static/site.css"')
        self.assertIsNotNone(finders.find("site.css"))

    def test_the_menu_is_only_there_after_the_login(self):
        self.assertNotContains(self.client.get(reverse("login")), "<nav")
        self.log_in()
        self.assertContains(self.client.get(reverse("listings")), "<nav")

    def test_the_menu_marks_the_page_you_are_on(self):
        self.log_in()
        self.assertContains(self.client.get(reverse("listings")), 'aria-current="page"', count=1)
        self.assertNotContains(self.client.get(reverse("login")), 'aria-current="page"')

    def test_a_403_says_what_happened_and_shows_the_way_back(self):
        self.log_in()
        response = self.client.get("/admin/")
        self.assertContains(response, "You cannot open this page", status_code=403)
        self.assertContains(response, "Go to the home page", status_code=403)


def luminance(colour):
    """How light a colour like "#1e6b3a" is, from 0 to 1 (the formula of WCAG 2.1)."""
    parts = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    red, green, blue = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one, other):
    dark, light = sorted([luminance(one), luminance(other)])
    return (light + 0.05) / (dark + 0.05)


class ContrastTests(SimpleTestCase):
    """The colours in static/site.css against WCAG 2.1 AA: 4.5 for text, 3 for lines."""

    PAIRS = [
        ("text", "background", 4.5),
        ("text", "surface", 4.5),
        ("brand", "background", 4.5),
        ("brand", "surface", 4.5),
        ("on-brand", "brand", 4.5),
        ("error", "error-background", 4.5),
        ("border", "background", 3),
        ("border", "surface", 3),
        ("focus", "background", 3),
        ("focus", "surface", 3),
    ]

    def test_the_formula_with_known_values(self):
        self.assertAlmostEqual(contrast("#000000", "#ffffff"), 21)
        self.assertAlmostEqual(contrast("#767676", "#ffffff"), 4.54, places=2)

    def test_our_colours_have_enough_contrast(self):
        stylesheet = Path(finders.find("site.css")).read_text(encoding="utf-8")
        colours = dict(re.findall(r"--([\w-]+): (#[0-9a-f]{6});", stylesheet))
        for front, back, minimum in self.PAIRS:
            with self.subTest(front=front, back=back):
                self.assertGreaterEqual(contrast(colours[front], colours[back]), minimum)
