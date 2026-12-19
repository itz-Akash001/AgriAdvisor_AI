"""SQLite persistence for AgriAdvisor AI."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "agriadvisor.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def connect():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, path TEXT NOT NULL, file_type TEXT NOT NULL,
            digest TEXT UNIQUE, chunk_count INTEGER DEFAULT 0,
            status TEXT DEFAULT 'active', created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            text TEXT NOT NULL, page INTEGER DEFAULT 1,
            FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT, rating TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            crop TEXT, district TEXT, language TEXT,
            question TEXT NOT NULL, answer TEXT NOT NULL,
            evidence_level TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_history_session ON search_history(session_id, id DESC);
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_salt BLOB NOT NULL,
            password_hash BLOB NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.execute("PRAGMA user_version = 3")


def create_user(username, salt, password_hash):
    with connect() as conn:
        conn.execute("INSERT INTO users(username,password_salt,password_hash) VALUES(?,?,?)",
                     (username.strip(), salt, password_hash))


def get_user(username):
    with connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE username=? COLLATE NOCASE", (username.strip(),)).fetchone()
        return dict(row) if row else None


def add_document(title, path, file_type, digest, count):
    with connect() as conn:
        old = conn.execute("SELECT id FROM documents WHERE digest=?", (digest,)).fetchone()
        if old:
            conn.execute("DELETE FROM chunks WHERE document_id=?", (old["id"],))
            conn.execute("UPDATE documents SET title=?, path=?, file_type=?, chunk_count=?, status='active' WHERE id=?",
                         (title, path, file_type, count, old["id"]))
            return old["id"]
        cur = conn.execute("INSERT INTO documents(title,path,file_type,digest,chunk_count,status) VALUES(?,?,?,?,?,'active')",
                           (title, path, file_type, digest, count))
        return cur.lastrowid


def replace_chunks(doc_id, chunks):
    with connect() as conn:
        conn.execute("DELETE FROM chunks WHERE document_id=?", (doc_id,))
        conn.executemany("INSERT INTO chunks(document_id,text,page) VALUES(?,?,?)",
                         [(doc_id, item["text"], item["page"]) for item in chunks])


def list_documents():
    with connect() as conn:
        rows = conn.execute("""SELECT d.*, COUNT(ch.id) AS actual_chunks
            FROM documents d LEFT JOIN chunks ch ON ch.document_id=d.id
            GROUP BY d.id ORDER BY d.created_at DESC, d.id DESC""").fetchall()
        return [dict(row, chunk_count=row["actual_chunks"]) for row in rows]


def get_active_chunks():
    with connect() as conn:
        rows = conn.execute("""SELECT ch.id AS chunk_id, ch.text, ch.page,
            d.id AS document_id, d.title, d.file_type, d.status
            FROM chunks ch JOIN documents d ON ch.document_id=d.id
            WHERE d.status='active' ORDER BY ch.id""").fetchall()
        return [dict(row, source=row["file_type"].upper()) for row in rows]


def delete_document(doc_id):
    with connect() as conn:
        row = conn.execute("SELECT path FROM documents WHERE id=?", (doc_id,)).fetchone()
        if row is None:
            return None
        conn.execute("DELETE FROM chunks WHERE document_id=?", (doc_id,))
        conn.execute("DELETE FROM documents WHERE id=?", (doc_id,))
        return row["path"]


def save_search(session_id, crop, district, language, question, answer, evidence_level):
    with connect() as conn:
        conn.execute("""INSERT INTO search_history
            (session_id,crop,district,language,question,answer,evidence_level)
            VALUES(?,?,?,?,?,?,?)""",
            (session_id, crop, district, language, question, answer, evidence_level))


def get_search_history(session_id, limit=100):
    with connect() as conn:
        rows = conn.execute("SELECT * FROM search_history WHERE session_id=? ORDER BY id DESC LIMIT ?",
                            (session_id, limit)).fetchall()
        return [dict(row) for row in rows]


def clear_search_history(session_id):
    with connect() as conn:
        conn.execute("DELETE FROM search_history WHERE session_id=?", (session_id,))


def save_feedback(question, rating):
    with connect() as conn:
        conn.execute("INSERT INTO feedback(question,rating) VALUES(?,?)", (question, rating))


def get_feedback_stats():
    with connect() as conn:
        rows = conn.execute("SELECT rating, COUNT(*) AS n FROM feedback GROUP BY rating").fetchall()
        return {row["rating"]: row["n"] for row in rows}
