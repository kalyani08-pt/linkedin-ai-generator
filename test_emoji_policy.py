import unittest
from unittest.mock import patch
import emoji
from emoji_policy import enforce_emoji_preference
from content_analyzer import analyze_content, validate_content
from prompt_builder import build_prompt
from backend import generate_linkedin_post

class EmojiPolicyTests(unittest.TestCase):
    def test_none(self):
        self.assertEqual(emoji.emoji_count(enforce_emoji_preference("Hello 🚀 👩‍💻", "None")), 0)

    def test_minimal(self):
        result = enforce_emoji_preference("My project.\n\n#AI", "Minimal", "Project showcase")
        self.assertEqual(emoji.emoji_count(result), 1)
        self.assertTrue(result.endswith("#AI"))
        self.assertIn("My project.", result)

    def test_moderate(self):
        result = enforce_emoji_preference("First paragraph.\nSecond paragraph.\n#AI", "Moderate")
        self.assertEqual(emoji.emoji_count(result), 3)
        self.assertTrue(result.endswith("#AI"))

    def test_cap(self):
        self.assertEqual(emoji.emoji_count(enforce_emoji_preference("🚀✨💡📌🎯🌟 Draft", "Minimal")), 2)

    def test_validation_and_prompt(self):
        checks = validate_content(analyze_content("Raw text"), "Short", 0, "Moderate")
        self.assertFalse(checks["Emoji count within 3-5"])
        self.assertIn("3-5 actual Unicode emojis", build_prompt("Topic", "Professional", "Tech", emojis="Moderate"))

    def test_generation_fallback(self):
        with patch("backend.request_text", return_value="A new project. #AI"):
            result = generate_linkedin_post("Topic", "Professional", "Tech", emojis="Minimal")
            self.assertEqual(emoji.emoji_count(result), 1)
