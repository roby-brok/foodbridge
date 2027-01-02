from datetime import timedelta

from django.conf import settings
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from listings.models import Listing
from reservations.models import Reservation


class ReservationPagesTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.donor = User.objects.create_user(username="maria", role=User.Role.DONOR)
        cls.charity = User.objects.create_user(
            username="samuel", role=User.Role.RECIPIENT, organisation="Example Food Bank"
        )
        cls.other = User.objects.create_user(username="other", role=User.Role.RECIPIENT)
        cls.admin = User.objects.create_user(username="ada", role=User.Role.ADMIN)

    def setUp(self):
        self.listing = Listing.objects.create(
            donor=self.donor,
            title="Mixed vegetables",
            category=Listing.Category.FRUIT_VEG,
            quantity=12,
            unit=Listing.Unit.KG,
            location="12 High Street, Northtown NT1 2AB",
            collection_deadline=timezone.now() + timedelta(days=1),
        )
        self.page = reverse("reserve", args=[self.listing.pk])
        self.client.force_login(self.charity)

    def reserve(self, **changes):
        in_two_hours = timezone.localtime() + timedelta(hours=2)
        data = {"collection_time": in_two_hours.strftime("%Y-%m-%dT%H:%M"), **changes}
        return self.client.post(self.page, data, follow=True)


@override_settings(RESERVATIONS_ON=True)
class ReservePageTests(ReservationPagesTestCase):
    """FB-07: a charity reserves the whole listing."""

    def test_an_anonymous_user_is_sent_to_the_login_page(self):
        self.client.logout()
        self.assertRedirects(self.client.get(self.page), f"{reverse('login')}?next={self.page}")

    def test_the_page_shows_the_food_and_one_field(self):
        response = self.client.get(self.page)
        for text in ("Mixed vegetables", "12 kg", "12 High Street, Northtown NT1 2AB"):
            self.assertContains(response, text)
        self.assertEqual(list(response.context["form"].fields), ["collection_time"])
        self.assertContains(response, 'type="datetime-local"', count=1)

    def test_after_reserving_the_charity_sees_the_food_and_a_message(self):
        response = self.reserve()
        self.assertRedirects(response, self.listing.get_absolute_url())
        self.assertContains(response, "You have reserved this food.")
        self.assertContains(response, "Example Food Bank")
        self.assertEqual(Reservation.objects.get().recipient, self.charity)

    def test_the_charity_is_never_taken_from_the_form(self):
        self.reserve(recipient=self.other.pk)
        self.assertEqual(Reservation.objects.get().recipient, self.charity)

    def test_a_missing_or_strange_time_gives_a_message(self):
        for value, message in (("", "This field is required."), ("soon", "Enter a valid date/time.")):
            with self.subTest(value=value):
                response = self.reserve(collection_time=value)
                self.assertFormError(response.context["form"], "collection_time", message)
        self.assertFalse(Reservation.objects.exists())

    def test_a_refused_time_stays_in_the_field(self):
        response = self.reserve(collection_time="2020-01-01T10:00")
        self.assertFormError(
            response.context["form"], "collection_time", "The collection time must be in the future."
        )
        self.assertContains(response, 'value="2020-01-01T10:00"')

    def test_the_form_uses_uk_time_in_summer_too(self):
        # 10:00 in the UK in July is 09:00 UTC
        Listing.objects.update(collection_deadline="2099-07-02T12:00Z")
        self.reserve(collection_time="2099-07-01T10:00")
        self.assertEqual(Reservation.objects.get().collection_time.isoformat(), "2099-07-01T09:00:00+00:00")

    def test_food_that_is_gone_sends_the_charity_to_the_food_list(self):
        Listing.objects.update(status=Listing.Status.COLLECTED)
        for response in (self.client.get(self.page, follow=True), self.reserve()):
            self.assertRedirects(response, reverse("listings"))
            self.assertContains(response, "This food is no longer available.")

    def test_a_listing_that_does_not_exist_gives_a_404(self):
        self.assertEqual(self.client.get(reverse("reserve", args=[999])).status_code, 404)

    def test_only_a_charity_sees_the_reserve_button_and_only_on_available_food(self):
        for user, shown in ((self.charity, True), (self.donor, False), (self.admin, False)):
            with self.subTest(user=user):
                self.client.force_login(user)
                self.assertEqual(self.page in self.client.get(self.listing.get_absolute_url()).content.decode(), shown)
        self.client.force_login(self.charity)
        for status in ("reserved", "collected", "expired"):
            with self.subTest(status=status):
                Listing.objects.update(status=status)
                self.assertNotContains(self.client.get(self.listing.get_absolute_url()), self.page)

    def test_late_food_has_no_reserve_button_while_available_is_still_saved(self):
        Listing.objects.update(collection_deadline=timezone.now() - timedelta(minutes=1))
        self.assertNotContains(self.client.get(self.listing.get_absolute_url()), self.page)


class SwitchTests(ReservationPagesTestCase):
    """FB-29: nobody can reserve while the switch is off."""

    @override_settings(RESERVATIONS_ON=False)
    def test_off_there_is_no_button_and_the_direct_link_does_nothing(self):
        self.assertNotContains(self.client.get(self.listing.get_absolute_url()), self.page)
        self.assertEqual(self.client.get(self.page).status_code, 404)
        self.assertEqual(self.reserve().status_code, 404)
        self.assertFalse(Reservation.objects.exists())

    def test_it_is_off_by_default(self):
        # change this test in the pull request that turns the switch on
        self.assertFalse(settings.RESERVATIONS_ON)


class YourReservationsTests(ReservationPagesTestCase):
    """FB-07: the charity finds its food again above the food on offer."""

    def setUp(self):
        super().setUp()
        Listing.objects.update(status=Listing.Status.RESERVED)
        Reservation.objects.create(
            listing=self.listing, recipient=self.charity, collection_time=timezone.now() + timedelta(hours=2)
        )

    def test_only_the_charity_has_the_list(self):
        for user, shown in ((self.charity, True), (self.other, False), (self.donor, False), (self.admin, False)):
            with self.subTest(user=user):
                self.client.force_login(user)
                text = self.client.get(reverse("listings")).content.decode()
                self.assertEqual("Your reservations" in text, shown)
                self.assertEqual("Mixed vegetables" in text, shown)

    def test_a_search_does_not_hide_the_reservations(self):
        self.assertContains(self.client.get(reverse("listings"), {"text": "cheese"}), "Mixed vegetables")


class CancelPageTests(ReservationPagesTestCase):
    """FB-08: the switch is off in these tests, because it stops only new reservations."""

    def setUp(self):
        super().setUp()
        Listing.objects.update(status=Listing.Status.RESERVED)
        self.reservation = Reservation.objects.create(
            listing=self.listing, recipient=self.charity, collection_time=timezone.now() + timedelta(hours=2)
        )
        self.link = reverse("cancel_reservation", args=[self.reservation.pk])

    def test_the_charity_cancels_and_sees_the_food_and_a_message(self):
        response = self.client.post(self.link, follow=True)
        self.assertRedirects(response, self.listing.get_absolute_url())
        self.assertContains(response, "The reservation is cancelled.")
        self.assertContains(response, '<span class="status">Available</span>', html=True)
        self.assertNotContains(response, "Example Food Bank")

    def test_pressing_cancel_twice_gives_a_message(self):
        self.client.post(self.link)
        self.assertContains(self.client.post(self.link, follow=True), "This reservation is not active any more.")

    def test_only_the_charity_and_an_admin_see_the_cancel_button(self):
        for user, shown in ((self.charity, True), (self.admin, True), (self.donor, False), (self.other, False)):
            with self.subTest(user=user):
                self.client.force_login(user)
                self.assertEqual(self.link in self.client.get(self.listing.get_absolute_url()).content.decode(), shown)

    def test_opening_the_link_cancels_nothing(self):
        self.assertEqual(self.client.get(self.link).status_code, 405)
        self.assertEqual(Reservation.objects.get().status, Reservation.Status.ACTIVE)

    def test_an_anonymous_user_is_sent_to_the_login_page(self):
        self.client.logout()
        self.assertRedirects(self.client.post(self.link), f"{reverse('login')}?next={self.link}")
        self.assertEqual(Reservation.objects.get().status, Reservation.Status.ACTIVE)

    def test_a_reservation_that_does_not_exist_gives_a_404(self):
        self.assertEqual(self.client.post(reverse("cancel_reservation", args=[999])).status_code, 404)
