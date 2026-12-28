"""Offline coverage for the description fallback when parsing attachments."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core.models import AcademicActivity, ActivityType
from engine.ai_agent import AcademicAIAgent


class DescriptionFallbackTests(unittest.TestCase):
    description = "Develop a sample service and submit a report before Friday."

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        attachment = Path(directory.name) / "sample.pdf"
        attachment.write_bytes(b"")
        self.activity = AcademicActivity(
            activity_id="a1", course_id="c1", course_name="Example course",
            activity_type=ActivityType.ASSIGNMENT, title="Sample assignment",
            description=self.description, local_file_path=str(attachment),
        )
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            self.agent = AcademicAIAgent(api_key="")

    def test_short_or_empty_extraction_uses_the_description(self):
        for extracted in ("", "  \n", "Scan header   " + " " * 30):
            with self.subTest(extracted=extracted), patch(
                "engine.ai_agent.DocumentParser.extract_text", return_value=extracted,
            ):
                summary = self.agent.analyze_document_and_summarize(self.activity)
                self.assertIn(self.description, summary)

    def test_usable_attachment_text_takes_precedence(self):
        extracted = "Write a separate design document for the attached exercise."
        with patch("engine.ai_agent.DocumentParser.extract_text", return_value=extracted):
            summary = self.agent.analyze_document_and_summarize(self.activity)
        self.assertIn(extracted, summary)
        self.assertNotIn(self.description, summary)

    def test_short_description_keeps_existing_messages(self):
        self.activity.description = "Short note" + " " * 30
        with patch("engine.ai_agent.DocumentParser.extract_text", return_value=""):
            summary = self.agent.analyze_document_and_summarize(self.activity)
        self.assertIn("Contents could not be textually extracted", summary)

        self.activity.local_file_path = ""
        self.assertIn("No document attached", self.agent.analyze_document_and_summarize(self.activity))
