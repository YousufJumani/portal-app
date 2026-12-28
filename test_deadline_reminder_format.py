import unittest

from core.models import AcademicActivity, ActivityType
from notifier.formatter import NotificationFormatter


class DeadlineReminderFormatTests(unittest.TestCase):
    def test_header_for_reminder_thresholds(self):
        activity = AcademicActivity("a1", "c1", "Example", ActivityType.ASSIGNMENT, "HW 1")
        for hours, header in (
            (-3, "🚨 URGENT *Deadline Reminder (Due Now)*"),
            (0, "🚨 URGENT *Deadline Reminder (Due Now)*"),
            (1, "🚨 URGENT *Deadline Reminder (1h Left)*"),
            (24, "🚨 URGENT *Deadline Reminder (24h Left)*"),
            (48, "⏰ *Deadline Reminder (48h Left)*"),
        ):
            with self.subTest(hours=hours):
                message = NotificationFormatter.format_deadline_reminder(activity, hours)
                self.assertEqual(message.splitlines()[0], header)
