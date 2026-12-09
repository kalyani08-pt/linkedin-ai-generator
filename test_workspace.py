import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
import database_manager as db

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = patch.object(db, "DB_PATH", str(Path(tmp.name) / "ui.db"))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=30).run()

    def test_generate_workspace(self):
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.radio[0].value, "Generate")
        self.assertTrue(any(x.label == "What is the main topic or idea?" for x in self.app.text_area))

    def test_library_workspace(self):
        self.app.radio[0].set_value("Library").run()
        self.assertFalse(self.app.exception)
        self.assertTrue(any(x.label == "Saved posts" for x in self.app.metric))

    def test_refinement_workspace(self):
        self.app.radio[0].set_value("Refine").run()
        self.assertFalse(self.app.exception)
        self.assertTrue(any(x.label == "Original draft (editable)" for x in self.app.text_area))
