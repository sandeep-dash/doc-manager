from json import dumps
from unittest import TestCase
from unittest.mock import patch

from app import gemini

POLICY_TEXT = (
    "Library members may keep borrowed books for 14 days before returning them."
)
QUESTION = "How long can members keep borrowed books?"


class DocumentAnswerTests(TestCase):
    def test_accepts_exact_quote(self):
        reply = dumps({"answer": "14 days", "source_quote": POLICY_TEXT})

        with patch.object(gemini, "_generate_text", return_value=reply):
            result = gemini.answer_question(POLICY_TEXT, QUESTION)

        self.assertEqual(result, ("14 days", POLICY_TEXT))

    def test_rejects_invented_quote(self):
        reply = dumps(
            {
                "answer": "21 days",
                "source_quote": (
                    "Library members may keep borrowed books for 21 days "
                    "before returning them."
                ),
            }
        )

        with patch.object(gemini, "_generate_text", return_value=reply):
            result = gemini.answer_question(POLICY_TEXT, QUESTION)

        self.assertEqual(result, ("The document does not say.", None))
