"""
Database layer - SQLite (no external server required)
"""
import sqlite3
from datetime import datetime, timezone
from typing import Optional
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quran_platform.db")

ABJAD_MAPPING = {
    "ا": 1, "ب": 2, "ج": 3, "د": 4, "ه": 5, "و": 6, "ز": 7, "ح": 8, "ط": 9,
    "ي": 10, "ك": 20, "ل": 30, "م": 40, "ن": 50, "س": 60, "ع": 70, "ف": 80, "ص": 90,
    "ق": 100, "ر": 200, "ش": 300, "ت": 400, "ث": 500, "خ": 600, "ذ": 700, "ض": 800, "ظ": 900, "غ": 1000
}


def _row(r) -> dict:
    d = dict(r)
    d["_id"] = d.get("id")
    return d


def _row_or_none(r) -> Optional[dict]:
    if r is None:
        return None
    return _row(r)


class Database:
    def __init__(self):
        self._create_tables()

    def _conn(self):
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def _create_tables(self):
        with self._conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    hashed_password TEXT NOT NULL,
                    role TEXT DEFAULT 'viewer',
                    created_at TEXT
                );
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY,
                    question TEXT,
                    category TEXT,
                    source TEXT
                );
                CREATE TABLE IF NOT EXISTS answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_id INTEGER,
                    answer TEXT,
                    user_id TEXT,
                    is_admin INTEGER DEFAULT 0,
                    approved INTEGER DEFAULT 0,
                    created_at TEXT,
                    upvotes INTEGER DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS translations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    surah INTEGER,
                    verse INTEGER,
                    language TEXT,
                    text TEXT,
                    user_id TEXT,
                    approved INTEGER DEFAULT 0,
                    created_at TEXT
                );
                CREATE TABLE IF NOT EXISTS definitions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    word TEXT,
                    language TEXT,
                    definition TEXT,
                    user_id TEXT,
                    approved INTEGER DEFAULT 0,
                    created_at TEXT
                );
            """)

    def _now(self):
        return datetime.now(timezone.utc).isoformat()

    def get_all_questions(self, skip=0, limit=100):
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM questions LIMIT ? OFFSET ?", (limit, skip)).fetchall()
        return [_row(r) for r in rows]

    def get_question_by_id(self, question_id: int):
        with self._conn() as conn:
            r = conn.execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone()
        return _row_or_none(r)

    def clear_questions(self):
        with self._conn() as conn:
            conn.execute("DELETE FROM questions")

    def bulk_insert_questions(self, questions: list):
        with self._conn() as conn:
            for q in questions:
                conn.execute(
                    "INSERT OR REPLACE INTO questions (id, question, category, source) VALUES (?, ?, ?, ?)",
                    (q.get("id"), q.get("question"), q.get("category"), q.get("source"))
                )

    def add_answer(self, question_id: int, answer_text: str, user_id: str, is_admin: bool = False):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO answers (question_id, answer, user_id, is_admin, approved, created_at, upvotes) VALUES (?, ?, ?, ?, ?, ?, 0)",
                (question_id, answer_text, user_id, int(is_admin), int(is_admin), self._now())
            )

    def get_answers_for_question(self, question_id: int, approved_only: bool = True):
        sql = "SELECT * FROM answers WHERE question_id = ?"
        params = [question_id]
        if approved_only:
            sql += " AND approved = 1"
        sql += " ORDER BY is_admin DESC"
        with self._conn() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [_row(r) for r in rows]

    def approve_answer(self, answer_id: str):
        with self._conn() as conn:
            conn.execute("UPDATE answers SET approved = 1 WHERE id = ?", (int(answer_id),))

    def get_pending_answers(self):
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM answers WHERE approved = 0").fetchall()
        return [_row(r) for r in rows]

    def add_translation(self, surah: int, verse: int, language: str, text: str, user_id: str):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO translations (surah, verse, language, text, user_id, approved, created_at) VALUES (?, ?, ?, ?, ?, 0, ?)",
                (surah, verse, language, text, user_id, self._now())
            )

    def get_translations(self, surah: int, verse: int, language: Optional[str] = None, approved_only: bool = True):
        sql = "SELECT * FROM translations WHERE surah = ? AND verse = ?"
        params = [surah, verse]
        if language:
            sql += " AND language = ?"
            params.append(language)
        if approved_only:
            sql += " AND approved = 1"
        with self._conn() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [_row(r) for r in rows]

    def approve_translation(self, translation_id: str):
        with self._conn() as conn:
            conn.execute("UPDATE translations SET approved = 1 WHERE id = ?", (int(translation_id),))

    def get_pending_translations(self):
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM translations WHERE approved = 0").fetchall()
        return [_row(r) for r in rows]

    def add_definition(self, word: str, language: str, definition: str, user_id: str):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO definitions (word, language, definition, user_id, approved, created_at) VALUES (?, ?, ?, ?, 0, ?)",
                (word, language, definition, user_id, self._now())
            )

    def get_definitions(self, word: str, language: Optional[str] = None, approved_only: bool = True):
        sql = "SELECT * FROM definitions WHERE word = ?"
        params = [word]
        if language:
            sql += " AND language = ?"
            params.append(language)
        if approved_only:
            sql += " AND approved = 1"
        with self._conn() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [_row(r) for r in rows]

    def approve_definition(self, definition_id: str):
        with self._conn() as conn:
            conn.execute("UPDATE definitions SET approved = 1 WHERE id = ?", (int(definition_id),))

    def get_pending_definitions(self):
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM definitions WHERE approved = 0").fetchall()
        return [_row(r) for r in rows]

    def create_user(self, username: str, email: str, hashed_password: str, role: str = "viewer"):
        try:
            with self._conn() as conn:
                conn.execute(
                    "INSERT INTO users (username, email, hashed_password, role, created_at) VALUES (?, ?, ?, ?, ?)",
                    (username, email, hashed_password, role, self._now())
                )
        except sqlite3.IntegrityError:
            pass

    def get_user_by_username(self, username: str):
        with self._conn() as conn:
            r = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return _row_or_none(r)

    def get_user_by_email(self, email: str):
        with self._conn() as conn:
            r = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return _row_or_none(r)

    def get_tajwid_mapping(self):
        return {"mappings": ABJAD_MAPPING}


db = Database()
