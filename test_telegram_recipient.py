import unittest
from unittest.mock import patch

from notifier.whatsapp import TelegramNotifier


class TelegramRecipientTests(unittest.TestCase):
    @patch("notifier.whatsapp.requests")
    def test_missing_or_blank_username_makes_no_request(self, http):
        for recipient, username in (
            (None, None),
            ("", ""),
            ("   ", None),
            ("   ", "@alice"),
            (None, " \t "),
            (" @ ", None),
        ):
            with self.subTest(recipient=recipient, username=username):
                http.reset_mock()
                notifier = TelegramNotifier(callmebot_username=username)
                with self.assertLogs("odocust.whatsapp", level="ERROR"):
                    self.assertIs(notifier.send_message(recipient, "hello"), False)
                http.get.assert_not_called()
                http.post.assert_not_called()

    @patch("notifier.whatsapp.requests")
    def test_callmebot_uses_explicit_or_configured_username(self, http):
        http.get.return_value.status_code = 200
        for recipient, username in (("@alice", "@other"), (None, "@alice"), ("", " @alice ")):
            with self.subTest(recipient=recipient, username=username):
                http.reset_mock()
                notifier = TelegramNotifier(callmebot_username=username)
                self.assertTrue(notifier.send_message(recipient, "hello"))
                http.get.assert_called_once_with(
                    "https://api.callmebot.com/text.php?user=@alice&text=hello", timeout=15
                )
                http.post.assert_not_called()

    @patch("notifier.whatsapp.requests")
    def test_blank_bot_recipient_makes_no_request(self, http):
        notifier = TelegramNotifier(bot_token="stub", chat_id="@channel")
        with self.assertLogs("odocust.whatsapp", level="ERROR"):
            self.assertIs(notifier.send_message("   ", "hello"), False)
        http.post.assert_not_called()
        http.get.assert_not_called()

    @patch("notifier.whatsapp.requests")
    def test_bot_still_uses_configured_chat(self, http):
        http.post.return_value.status_code = 200
        notifier = TelegramNotifier(bot_token="stub", chat_id="@channel")
        self.assertTrue(notifier.send_message(None, "hello"))
        http.post.assert_called_once()
        self.assertEqual(http.post.call_args.kwargs["json"]["chat_id"], "@channel")
        http.get.assert_not_called()
