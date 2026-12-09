import unittest
from content_analyzer import analyze_content, validate_content

class ContentAnalyzerTests(unittest.TestCase):
    def test_counts(self):
        m = analyze_content("Data science is fun. Data matters! #AI 🚀")
        self.assertEqual(m["words"], 6)
        self.assertEqual(m["sentences"], 2)
        self.assertEqual(m["hashtags"], ["#AI"])
        self.assertEqual(m["emoji_count"], 1)
        self.assertIn(("data", 2), m["keywords"])

    def test_empty(self):
        m = analyze_content("")
        self.assertEqual(m["words"], 0)
        self.assertIsNone(m["readability"])

    def test_validation(self):
        m = analyze_content("Great work! #AI")
        checks = validate_content(m, "Short", 1, "None")
        self.assertFalse(checks["Word count within 50-90 words"])
        self.assertTrue(checks["Exactly 1 hashtags"])
        self.assertTrue(checks["No emojis"])

if __name__ == "__main__":
    unittest.main()
