import sqlite3
import os

# Store the database file directly in the project root folder to avoid folder permission issues
DB_PATH = "posts_history.db"

def init_db():
    """Initializes the SQLite database and creates the posts table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            tone TEXT,
            industry TEXT,
            content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_post(topic: str, tone: str, industry: str, content: str):
    """Saves a generated post into the database."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO posts (topic, tone, industry, content)
        VALUES (?, ?, ?, ?)
    """, (topic, tone, industry, content))
    conn.commit()
    conn.close()

def fetch_post_history():
    """Retrieves all past generated posts from the database."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT topic, tone, industry, content, created_at FROM posts ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows