import unittest
from unittest.mock import patch
from refinement import build_refinement_prompt, parse_versions
from semantic_compare import cosine_similarity, semantic_similarity, numeric_changes

class RefinementTests(unittest.TestCase):
    def test_prompt(self):
        prompt, count = build_refinement_prompt("Completed 9 months.", "Generate alternative versions")
        self.assertEqual(count, 3)
        self.assertIn("Completed 9 months.", prompt)

    def test_parse(self):
        self.assertEqual(parse_versions('["One","Two","Three"]', 3), ["One","Two","Three"])
        for raw in ['["One","One"]', '[""]', 'not json']:
            with self.assertRaises(ValueError):
                parse_versions(raw, 2)

    def test_invalid_draft(self):
        with self.assertRaises(ValueError):
            build_refinement_prompt(" ", "Improve grammar")

    def test_cosine(self):
        self.assertAlmostEqual(cosine_similarity([1,0],[1,0]), 1)
        self.assertAlmostEqual(cosine_similarity([1,0],[0,1]), 0)

    def test_semantic_pooling(self):
        class FakeModel:
            def encode(self, texts, normalize_embeddings=True):
                return [[1,0] for _ in texts]
        self.assertAlmostEqual(semantic_similarity("Original", "Rewrite", FakeModel()), 1)

    def test_numeric_changes(self):
        self.assertEqual(numeric_changes("9 months", "10 months"), (["9"], ["10"]))

    def test_backend_mock(self):
        from backend import refine_post
        with patch("backend.request_text", return_value='["Corrected draft."]') as mock:
            self.assertEqual(refine_post("Draft", "Improve grammar"), ["Corrected draft."])
            self.assertTrue(mock.call_args.kwargs["json_output"])

if __name__ == "__main__":
    unittest.main()
