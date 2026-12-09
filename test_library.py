import unittest
import tempfile
import sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
import database_manager as db
from library_export import export_csv, export_json, export_txt

class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = str(Path(self.tmp.name) / "test.db")
        patcher = patch.object(db, "DB_PATH", self.path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_migration(self):
        with closing(sqlite3.connect(self.path)) as conn, conn:
            conn.execute("CREATE TABLE posts(id INTEGER PRIMARY KEY,topic TEXT,tone TEXT,industry TEXT,content TEXT,created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
            conn.execute("INSERT INTO posts(topic,content) VALUES ('Old','Original content')")
        db.init_db()
        db.init_db()
        self.assertEqual(db.list_posts()[0]["content"], "Original content")
        self.assertEqual(db.list_posts()[0]["favorite"], 0)

    def test_search_filters(self):
        db.save_post("Data internship","Professional","Tech","Learning Python",category="Internship")
        db.save_post("Project","Casual","Tech","Building AI",category="Project")
        self.assertEqual(len(db.list_posts("PYTHON")),1)
        self.assertEqual(len(db.list_posts(category="Internship",tone="Professional")),1)
        self.assertEqual(db.list_posts(query="' OR 1=1 --"),[])

    def test_edit_favorite_delete(self):
        pid = db.save_post("Topic","Tone","Industry","First")
        db.edit_post(pid,"Second")
        db.set_favorite(pid,True)
        self.assertEqual(db.list_posts(favorites=True)[0]["content"],"Second")
        self.assertEqual(db.library_stats()["favorites"],1)
        db.delete_post(pid)
        self.assertEqual(db.library_stats()["total"],0)

    def test_refined_source(self):
        db.save_post("Topic","Tone","Industry","Original")
        db.save_post("Refined","Tone","Industry","Rewrite",kind="refined",source_content="Original",preferences={"operation":"Shorten"})
        self.assertEqual(db.library_stats()["refined"],1)
        self.assertEqual(db.list_posts()[0]["source_content"],"Original")
        self.assertEqual(len(db.fetch_post_history()),2)

    def test_export(self):
        posts = [{"topic":"Topic","content":"=1+1"}]
        self.assertIn("'=1+1",export_csv(posts))
        self.assertIn("=1+1",export_json(posts))
        self.assertIn("Topic",export_txt(posts))

    def test_date_filter(self):
        db.save_post("Topic","Tone","Industry","Content")
        self.assertEqual(db.list_posts(end_date="1900-01-01"),[])
        self.assertEqual(len(db.list_posts(start_date="1900-01-01")),1)

if __name__ == "__main__":
    unittest.main()
