"""SQLite content library with additive, backward-compatible migration."""
import sqlite3
import json
from contextlib import contextmanager
from pathlib import Path
DB_PATH = str(Path(__file__).resolve().parent / "posts_history.db")

@contextmanager
def connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def init_db():
    with connection() as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("""CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT, tone TEXT,
            industry TEXT, content TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(posts)")}
        for name, definition in {
            "category": "TEXT DEFAULT 'General'",
            "preferences": "TEXT DEFAULT '{}'",
            "favorite": "INTEGER NOT NULL DEFAULT 0",
            "kind": "TEXT DEFAULT 'original'",
            "source_content": "TEXT",
            "updated_at": "TEXT"
        }.items():
            if name not in columns:
                conn.execute(f"ALTER TABLE posts ADD COLUMN {name} {definition}")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_posts_category ON posts(category)")

def save_post(topic, tone, industry, content, *, category="General", preferences=None,
              kind="original", source_content=None):
    if not content.strip():
        raise ValueError("Post cannot be empty.")
    init_db()
    with connection() as conn:
        cursor = conn.execute("""INSERT INTO posts
            (topic,tone,industry,content,category,preferences,kind,source_content)
            VALUES (?,?,?,?,?,?,?,?)""", (topic,tone,industry,content,category,
            json.dumps(preferences or {}, ensure_ascii=False),kind,source_content))
        return cursor.lastrowid

def fetch_post_history():
    init_db()
    with connection() as conn:
        return [tuple(row) for row in conn.execute(
            "SELECT topic,tone,industry,content,created_at FROM posts ORDER BY id DESC")]

def list_posts(query="", category=None, tone=None, favorites=False, start_date=None, end_date=None):
    init_db()
    conditions, params = [], []
    if query.strip():
        needle = query.strip().lower()
        conditions.append("(instr(lower(coalesce(topic,'')),?) > 0 OR instr(lower(coalesce(content,'')),?) > 0)")
        params.extend([needle,needle])
    for field, value in (("category",category),("tone",tone)):
        if value is not None:
            conditions.append(f"{field} = ?")
            params.append(value)
    if favorites:
        conditions.append("favorite = 1")
    if start_date:
        conditions.append("date(created_at) >= ?")
        params.append(str(start_date))
    if end_date:
        conditions.append("date(created_at) <= ?")
        params.append(str(end_date))
    sql = "SELECT * FROM posts" + (" WHERE " + " AND ".join(conditions) if conditions else "") + " ORDER BY id DESC"
    with connection() as conn:
        return [dict(row) for row in conn.execute(sql,params)]

def edit_post(post_id, content):
    if not content.strip():
        raise ValueError("Post cannot be empty.")
    with connection() as conn:
        return conn.execute("UPDATE posts SET content=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (content,post_id)).rowcount

def set_favorite(post_id, favorite):
    with connection() as conn:
        return conn.execute("UPDATE posts SET favorite=? WHERE id=?", (int(bool(favorite)),post_id)).rowcount

def delete_post(post_id):
    with connection() as conn:
        return conn.execute("DELETE FROM posts WHERE id=?", (post_id,)).rowcount

def library_stats():
    init_db()
    with connection() as conn:
        row = conn.execute("SELECT count(*) total, coalesce(sum(favorite),0) favorites, coalesce(sum(kind='refined'),0) refined FROM posts").fetchone()
        return dict(row)
