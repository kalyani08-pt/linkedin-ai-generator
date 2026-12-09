import unittest
from unittest.mock import patch, MagicMock
from evaluation import evaluate_output, run_evaluation
from backend import request_text, GenerationError, refine_post
from prompt_builder import build_prompt
from semantic_compare import numeric_changes

class EvaluationTests(unittest.TestCase):
    def test_compliant(self):
        result=evaluate_output("Data quality improves decisions. "*15+" #AI #Data",{"length":"Short","hashtag_count":2,"emojis":"None"})
        self.assertTrue(result["passed"])
        self.assertEqual(result["compliance"],1)

    def test_noncompliant(self):
        result=evaluate_output("Too short! 🚀 #AI",{"length":"Short","hashtag_count":0,"emojis":"None"})
        self.assertFalse(result["passed"])
        self.assertEqual(result["compliance"],0)

    def test_fixture_report(self):
        report=run_evaluation()
        self.assertEqual(report["mode"],"synthetic fixtures")
        self.assertEqual(report["summary"]["fixture"]["attempts"],3)

    def test_prompt_constraints(self):
        prompt=build_prompt("Topic","Professional","Tech",length="Short",hashtag_count=0,emojis="None")
        self.assertIn("50-90 words",prompt)
        self.assertIn("exactly 0",prompt)
        self.assertIn("Never invent",prompt)

    def test_missing_key(self):
        with patch.dict("os.environ",{"GEMINI_API_KEY":""}):
            with self.assertRaisesRegex(GenerationError,"GEMINI_API_KEY"):
                request_text("Test")

    def test_service_errors(self):
        for code, message in [(503,"temporarily unavailable"),(429,"quota"),(404,"unavailable"),(400,"API key")]:
            with self.subTest(code=code), patch.dict("os.environ",{"GEMINI_API_KEY":"test"}), patch("backend.genai.Client") as client:
                error=Exception("private details")
                error.code=code
                client.return_value.__enter__.return_value.models.generate_content.side_effect=error
                with self.assertRaisesRegex(GenerationError,message):
                    request_text("Test")

    def test_empty_response(self):
        with patch.dict("os.environ",{"GEMINI_API_KEY":"test"}), patch("backend.genai.Client") as client:
            client.return_value.__enter__.return_value.models.generate_content.return_value=MagicMock(text="")
            with self.assertRaisesRegex(GenerationError,"no post"):
                request_text("Test")

    def test_invalid_refinement_response(self):
        with patch("backend.request_text",return_value="not JSON"):
            with self.assertRaises(GenerationError):
                refine_post("Draft","Improve grammar")

    def test_numeric_change(self):
        self.assertEqual(numeric_changes("Revenue rose 10%.","Revenue rose 20%."),(["10%"],["20%"]))
