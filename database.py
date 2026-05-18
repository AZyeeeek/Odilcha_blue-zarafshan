"""
database.py — all DB access lives here.

Tables
------
state        : single-row table; stores current_day (int) and today_question (text)
users        : user_id, username, first_name, score
answers      : id, user_id, day, question, answer_text, evaluated (NULL/1/0), notified (0/1)
"""

import sqlite3
from contextlib import contextmanager
from typing import Optional

from config import DB_PATH


# ─────────────────────────── connection helper ───────────────────────────────

@contextmanager
def _conn():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


# ─────────────────────────── bootstrap ──────────────────────────────────────

def init_db() -> None:
    with _conn() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS state (
                id              INTEGER PRIMARY KEY CHECK (id = 1),
                current_day     INTEGER NOT NULL DEFAULT 0,
                today_question  TEXT    NOT NULL DEFAULT ''
            );

            INSERT OR IGNORE INTO state (id, current_day, today_question)
            VALUES (1, 0, '');

            CREATE TABLE IF NOT EXISTS users (
                user_id     INTEGER PRIMARY KEY,
                username    TEXT,
                first_name  TEXT,
                score       INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS answers (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                day         INTEGER NOT NULL,
                question    TEXT    NOT NULL,
                answer_text TEXT    NOT NULL,
                evaluated   INTEGER,          -- NULL=pending, 1=TRUE, 0=FALSE
                notified    INTEGER NOT NULL DEFAULT 0,
                UNIQUE (user_id, day)
            );
        """)


# ─────────────────────────── state helpers ───────────────────────────────────

def get_state() -> dict:
    with _conn() as con:
        row = con.execute("SELECT current_day, today_question FROM state WHERE id=1").fetchone()
        return {"current_day": row["current_day"], "today_question": row["today_question"]}


def advance_day(new_question: str) -> int:
    """Increment current_day by 1, set the new question. Returns new day number."""
    with _conn() as con:
        con.execute("""
            UPDATE state
               SET current_day    = current_day + 1,
                   today_question = ?
             WHERE id = 1
        """, (new_question,))
        row = con.execute("SELECT current_day FROM state WHERE id=1").fetchone()
        return row["current_day"]


# ─────────────────────────── user helpers ────────────────────────────────────

def upsert_user(user_id: int, username: Optional[str], first_name: str) -> None:
    with _conn() as con:
        con.execute("""
            INSERT INTO users (user_id, username, first_name, score)
            VALUES (?, ?, ?, 0)
            ON CONFLICT(user_id) DO UPDATE
               SET username   = excluded.username,
                   first_name = excluded.first_name
        """, (user_id, username, first_name))


def get_user(user_id: int) -> Optional[sqlite3.Row]:
    with _conn() as con:
        return con.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()


def add_score(user_id: int, points: int = 1) -> int:
    """Add points to user; returns new total score."""
    with _conn() as con:
        con.execute("UPDATE users SET score = score + ? WHERE user_id=?", (points, user_id))
        row = con.execute("SELECT score FROM users WHERE user_id=?", (user_id,)).fetchone()
        return row["score"]


def get_leaderboard(limit: int = 10) -> list:
    with _conn() as con:
        rows = con.execute("""
            SELECT first_name, username, score
              FROM users
             ORDER BY score DESC
             LIMIT ?
        """, (limit,)).fetchall()
        return [dict(r) for r in rows]


# ─────────────────────────── answer helpers ──────────────────────────────────

def already_answered(user_id: int, day: int) -> bool:
    with _conn() as con:
        row = con.execute(
            "SELECT 1 FROM answers WHERE user_id=? AND day=?", (user_id, day)
        ).fetchone()
        return row is not None


def save_answer(user_id: int, day: int, question: str, answer_text: str) -> int:
    """Insert a new answer. Returns the answer row id."""
    with _conn() as con:
        cur = con.execute("""
            INSERT INTO answers (user_id, day, question, answer_text)
            VALUES (?, ?, ?, ?)
        """, (user_id, day, question, answer_text))
        return cur.lastrowid


def get_answer(answer_id: int) -> Optional[sqlite3.Row]:
    with _conn() as con:
        return con.execute("SELECT * FROM answers WHERE id=?", (answer_id,)).fetchone()


def evaluate_answer(answer_id: int, is_correct: bool) -> Optional[dict]:
    """
    Mark answer as evaluated.
    Returns dict with user_id and new score if correct, else just user_id.
    Returns None if answer not found or already evaluated.
    """
    with _conn() as con:
        row = con.execute("SELECT * FROM answers WHERE id=?", (answer_id,)).fetchone()
        if row is None or row["evaluated"] is not None:
            return None

        verdict = 1 if is_correct else 0
        con.execute("UPDATE answers SET evaluated=? WHERE id=?", (verdict, answer_id))

        new_score = None
        if is_correct:
            con.execute(
                "UPDATE users SET score = score + 1 WHERE user_id=?", (row["user_id"],)
            )
            score_row = con.execute(
                "SELECT score FROM users WHERE user_id=?", (row["user_id"],)
            ).fetchone()
            new_score = score_row["score"]

        return {"user_id": row["user_id"], "new_score": new_score, "is_correct": is_correct}


def get_pending_answers() -> list:
    """All answers not yet evaluated."""
    with _conn() as con:
        rows = con.execute("""
            SELECT a.*, u.first_name, u.username
              FROM answers a
              JOIN users   u ON a.user_id = u.user_id
             WHERE a.evaluated IS NULL
             ORDER BY a.id ASC
        """).fetchall()
        return [dict(r) for r in rows]


def get_day_stats(day: int) -> dict:
    """Return answer count + correct count for a given day."""
    with _conn() as con:
        total = con.execute(
            "SELECT COUNT(*) AS c FROM answers WHERE day=?", (day,)
        ).fetchone()["c"]
        correct = con.execute(
            "SELECT COUNT(*) AS c FROM answers WHERE day=? AND evaluated=1", (day,)
        ).fetchone()["c"]
        return {"total": total, "correct": correct}
