import unittest

from core.models import AcademicActivity, ActivityType
from notifier.formatter import NotificationFormatter


class DescriptionTruncationTests(unittest.TestCase):
    def format_details(self, description):
        activity = AcademicActivity(
            "a1", "c1", "SE", ActivityType.ASSIGNMENT, "HW 1", description=description
        )
        message = NotificationFormatter.format_new_activity(activity)
        return message.partition("💬 *Details:*\n")[2]

    def test_removes_space_before_ellipsis(self):
        self.assertEqual(self.format_details("word " * 60), "word " * 49 + "word...")

    def test_trims_only_trailing_whitespace_at_the_cutoff(self):
        prefix = " " + "x" * 246
        self.assertEqual(self.format_details(prefix + " \t\nmore"), prefix + "...")

    def test_keeps_all_250_characters_when_cutting_inside_a_word(self):
        self.assertEqual(self.format_details("x" * 251), "x" * 250 + "...")

    def test_preserves_descriptions_up_to_250_characters(self):
        for description in ("short \t", "word " * 50):
            with self.subTest(length=len(description)):
                self.assertEqual(self.format_details(description), description)
