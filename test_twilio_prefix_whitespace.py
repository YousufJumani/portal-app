import unittest
from unittest.mock import patch

from notifier.whatsapp import TwilioWhatsAppNotifier, get_whatsapp_notifier

SENDER = "whatsapp:+14155238886"
RECIPIENT = "whatsapp:+12025550101"


def variants(number):
    return (
        number,
        f"  {number}  ",
        f"\t{number}\n",
        f"whatsapp:{number}",
        f"  whatsapp:{number}  ",
        f"whatsapp: {number}",
        f"WhatsApp:{number}",
        f" WHATSAPP:{number}",
    )


@patch("notifier.whatsapp.requests.post")
class TwilioPrefixWhitespaceTests(unittest.TestCase):
    def test_sender_and_recipient_get_exactly_one_prefix(self, post):
        post.return_value.status_code = 201
        for sender, recipient in zip(variants("+14155238886"), variants("+12025550101")):
            with self.subTest(sender=sender, recipient=recipient):
                post.reset_mock()
                notifier = TwilioWhatsAppNotifier("sid", "token", sender)
                self.assertEqual(notifier.from_number, SENDER)
                self.assertTrue(notifier.send_message(recipient, "Test"))
                data = post.call_args.kwargs["data"]
                self.assertEqual((data["From"], data["To"]), (SENDER, RECIPIENT))

    def test_missing_sender_stops_before_post(self, post):
        for sender in (None, "", "   ", "whatsapp:", "  WhatsApp:  "):
            with self.subTest(sender=sender):
                notifier = get_whatsapp_notifier(
                    "twilio",
                    twilio_account_sid="sid",
                    twilio_auth_token="token",
                    twilio_whatsapp_from=sender,
                )
                self.assertEqual(notifier.from_number, "")
                with self.assertLogs("odocust.whatsapp", level="ERROR") as logs:
                    self.assertFalse(notifier.send_message(RECIPIENT, "Test"))
                self.assertIn("sender number is blank", logs.output[0])
                post.assert_not_called()

    def test_recipient_without_a_number_stops_before_post(self, post):
        notifier = TwilioWhatsAppNotifier("sid", "token", SENDER)
        for recipient in (None, "whatsapp:", "  WhatsApp:  "):
            with self.subTest(recipient=recipient):
                with self.assertLogs("odocust.whatsapp", level="ERROR") as logs:
                    self.assertFalse(notifier.send_message(recipient, "Test"))
                self.assertIn("recipient number is blank", logs.output[0])
                post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
