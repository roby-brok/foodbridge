from datetime import datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.test import SimpleTestCase

from listings.models import Listing

UK = ZoneInfo("Europe/London")
DEADLINE = datetime(2026, 12, 22, 18, 0, tzinfo=UK)
Status = Listing.Status


class CurrentStatusTests(SimpleTestCase):
    """FB-05: the status that people see, which also looks at the deadline."""

    def status_at(self, now, status, deadline=DEADLINE):
        listing = Listing(status=status, collection_deadline=deadline)
        with patch("listings.models.timezone.now", return_value=now):
            return listing.current_status

    def test_before_the_deadline_every_status_stays_the_same(self):
        for status in Status:
            with self.subTest(status=status):
                self.assertEqual(self.status_at(DEADLINE - timedelta(minutes=1), status), status)

    def test_an_available_listing_is_expired_after_the_deadline(self):
        self.assertEqual(self.status_at(DEADLINE + timedelta(minutes=1), Status.AVAILABLE), Status.EXPIRED)

    def test_a_reserved_listing_is_expired_after_the_deadline(self):
        # docs/erd.md: expired if the deadline has passed
        self.assertEqual(self.status_at(DEADLINE + timedelta(minutes=1), Status.RESERVED), Status.EXPIRED)

    def test_collected_food_never_becomes_expired(self):
        self.assertEqual(self.status_at(DEADLINE + timedelta(minutes=1), Status.COLLECTED), Status.COLLECTED)

    def test_a_listing_is_expired_at_the_deadline_itself(self):
        # the same limit as for a new listing: its deadline must be later than now
        self.assertEqual(self.status_at(DEADLINE, Status.AVAILABLE), Status.EXPIRED)

    def test_the_deadline_is_in_uk_time_in_summer_too(self):
        # 18:00 in the UK in July is 17:00 UTC
        deadline = datetime(2026, 7, 1, 18, 0, tzinfo=UK)
        utc = ZoneInfo("UTC")
        before, after = datetime(2026, 7, 1, 16, 59, tzinfo=utc), datetime(2026, 7, 1, 17, 1, tzinfo=utc)
        self.assertEqual(self.status_at(before, Status.AVAILABLE, deadline), Status.AVAILABLE)
        self.assertEqual(self.status_at(after, Status.AVAILABLE, deadline), Status.EXPIRED)

    def test_the_status_has_a_word_to_show(self):
        self.assertEqual(self.status_at(DEADLINE + timedelta(minutes=1), Status.AVAILABLE).label, "Expired")

    def test_looking_at_the_status_does_not_change_the_saved_one(self):
        # saving Expired is the job of the FB-11 command
        listing = Listing(status=Status.AVAILABLE, collection_deadline=DEADLINE)
        with patch("listings.models.timezone.now", return_value=DEADLINE + timedelta(minutes=1)):
            self.assertEqual(listing.current_status, Status.EXPIRED)
        self.assertEqual(listing.status, Status.AVAILABLE)
