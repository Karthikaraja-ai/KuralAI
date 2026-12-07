
"""
KuralAI Database Layer
Supports SQLite for local development and PostgreSQL for production.
"""

import sqlite3
import json
import uuid

from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

import psycopg
from psycopg.rows import dict_row

from ..config import settings


# ---------------------------------------------------------
# CONNECTION
# ---------------------------------------------------------

def get_connection():
    """Connect to PostgreSQL when DATABASE_URL is configured;
    otherwise use the local SQLite database.
    """

    if settings.use_postgres:
        database_url = settings.DATABASE_URL.strip()

        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://", "postgresql://", 1
            )

        return psycopg.connect(
            database_url,
            row_factory=dict_row
        )

    conn = sqlite3.connect(settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _execute(cursor, query: str, params=()):
    """Execute SQL using the placeholder style of the active database."""

    if settings.use_postgres:
        query = query.replace("?", "%s")

    cursor.execute(query, params)
    return cursor


def _insert_id(cursor, query: str, params=()):
    """Insert a record and return its generated ID."""

    if settings.use_postgres:
        query = query.replace("?", "%s")
        cursor.execute(query + " RETURNING id", params)
        row = cursor.fetchone()
        return row["id"]

    cursor.execute(query, params)
    return cursor.lastrowid


# ---------------------------------------------------------
# DATABASE INITIALIZATION
# ---------------------------------------------------------

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        if settings.use_postgres:
            # PostgreSQL schema
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id BIGSERIAL PRIMARY KEY,
                    email TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    hashed_password TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    user_id BIGINT NOT NULL,
                    title TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id BIGSERIAL PRIMARY KEY,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    intent TEXT,
                    language TEXT,
                    audio_text TEXT,
                    is_demo_mode BOOLEAN DEFAULT FALSE,
                    steps TEXT,
                    code_or_formula TEXT,
                    everyday_example TEXT,
                    practice_question TEXT,
                    follow_ups TEXT,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(conversation_id)
                        REFERENCES conversations(id) ON DELETE CASCADE
                )
            """)

            cursor.execute("""
                ALTER TABLE messages
                ADD COLUMN IF NOT EXISTS steps TEXT
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id BIGSERIAL PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    intent TEXT,
                    language TEXT,
                    timestamp TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)

        else:
            # Existing SQLite schema
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    hashed_password TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    intent TEXT,
                    language TEXT,
                    audio_text TEXT,
                    is_demo_mode INTEGER DEFAULT 0,
                    steps TEXT,
                    code_or_formula TEXT,
                    everyday_example TEXT,
                    practice_question TEXT,
                    follow_ups TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(conversation_id)
                        REFERENCES conversations(id) ON DELETE CASCADE
                )
            """)

            # Safe migration for existing SQLite databases
            try:
                cursor.execute(
                    "ALTER TABLE messages ADD COLUMN steps TEXT"
                )
            except sqlite3.OperationalError:
                pass

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    intent TEXT,
                    language TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

        conn.commit()

    finally:
        conn.close()


# ---------------------------------------------------------
# USER CRUD
# ---------------------------------------------------------

def create_user(
    email: str,
    name: str,
    hashed_password: str
) -> Optional[Dict[str, Any]]:

    conn = get_connection()
    cursor = conn.cursor()

    normalized_email = email.strip().lower()
    normalized_name = name.strip()

    try:
        user_id = _insert_id(
            cursor,
            """
            INSERT INTO users (email, name, hashed_password)
            VALUES (?, ?, ?)
            """,
            (normalized_email, normalized_name, hashed_password)
        )

        conn.commit()

        return {
            "id": user_id,
            "email": normalized_email,
            "name": normalized_name,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

    except (sqlite3.IntegrityError, psycopg.IntegrityError):
        conn.rollback()
        return None

    finally:
        conn.close()


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()

    try:
        cursor = conn.cursor()
        _execute(
            cursor,
            """
            SELECT id, email, name, hashed_password, created_at
            FROM users
            WHERE email = ?
            """,
            (email.strip().lower(),)
        )

        row = cursor.fetchone()
        return dict(row) if row else None

    finally:
        conn.close()


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()

    try:
        cursor = conn.cursor()
        _execute(
            cursor,
            """
            SELECT id, email, name, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        )

        row = cursor.fetchone()
        return dict(row) if row else None

    finally:
        conn.close()


# ---------------------------------------------------------
# CONVERSATION CRUD
# ---------------------------------------------------------

def create_conversation(
    user_id: int,
    title: str = "New Conversation",
    conv_id: Optional[str] = None
) -> Dict[str, Any]:

    c_id = conv_id or f"conv_{uuid.uuid4().hex[:12]}"
    conn = get_connection()

    now = datetime.now(timezone.utc).isoformat()

    try:
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            INSERT INTO conversations
                (id, user_id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (c_id, user_id, title, now, now)
        )

        conn.commit()

        return {
            "id": c_id,
            "user_id": user_id,
            "title": title,
            "created_at": now,
            "updated_at": now,
            "message_count": 0
        }

    finally:
        conn.close()


def list_user_conversations(
    user_id: int,
    search_query: Optional[str] = None
) -> List[Dict[str, Any]]:

    conn = get_connection()

    try:
        cursor = conn.cursor()

        if search_query and search_query.strip():
            term = f"%{search_query.strip()}%"

            query = """
                SELECT
                    c.id,
                    c.user_id,
                    c.title,
                    c.created_at,
                    c.updated_at,
                    COUNT(m.id) AS message_count,
                    MAX(m.created_at) AS last_message_at
                FROM conversations c
                LEFT JOIN messages m ON c.id = m.conversation_id
                WHERE c.user_id = ?
                  AND (c.title LIKE ? OR m.content LIKE ?)
                GROUP BY c.id
                ORDER BY c.updated_at DESC
            """

            _execute(cursor, query, (user_id, term, term))

        else:
            query = """
                SELECT
                    c.id,
                    c.user_id,
                    c.title,
                    c.created_at,
                    c.updated_at,
                    COUNT(m.id) AS message_count,
                    MAX(m.created_at) AS last_message_at
                FROM conversations c
                LEFT JOIN messages m ON c.id = m.conversation_id
                WHERE c.user_id = ?
                GROUP BY c.id
                ORDER BY c.updated_at DESC
            """

            _execute(cursor, query, (user_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()


def get_conversation(
    conv_id: str,
    user_id: int
) -> Optional[Dict[str, Any]]:

    conn = get_connection()

    try:
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            SELECT id, user_id, title, created_at, updated_at
            FROM conversations
            WHERE id = ? AND user_id = ?
            """,
            (conv_id, user_id)
        )

        row = cursor.fetchone()
        return dict(row) if row else None

    finally:
        conn.close()


def rename_conversation(
    conv_id: str,
    user_id: int,
    new_title: str
) -> bool:

    conn = get_connection()
    now = datetime.now(timezone.utc).isoformat()

    try:
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            UPDATE conversations
            SET title = ?, updated_at = ?
            WHERE id = ? AND user_id = ?
            """,
            (new_title.strip(), now, conv_id, user_id)
        )

        affected = cursor.rowcount
        conn.commit()

        return affected > 0

    finally:
        conn.close()


def touch_conversation(conv_id: str):
    conn = get_connection()
    now = datetime.now(timezone.utc).isoformat()

    try:
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            UPDATE conversations
            SET updated_at = ?
            WHERE id = ?
            """,
            (now, conv_id)
        )

        conn.commit()

    finally:
        conn.close()


def delete_conversation(
    conv_id: str,
    user_id: int
) -> bool:

    conn = get_connection()

    try:
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            DELETE FROM conversations
            WHERE id = ? AND user_id = ?
            """,
            (conv_id, user_id)
        )

        affected = cursor.rowcount
        conn.commit()

        return affected > 0

    finally:
        conn.close()


# ---------------------------------------------------------
# MESSAGE CRUD
# ---------------------------------------------------------

def save_message(
    conversation_id: str,
    role: str,
    content: str,
    intent: Optional[str] = None,
    language: Optional[str] = None,
    audio_text: Optional[str] = None,
    is_demo_mode: bool = False,
    steps: Optional[List[str]] = None,
    code_or_formula: Optional[str] = None,
    everyday_example: Optional[str] = None,
    practice_question: Optional[str] = None,
    follow_ups: Optional[List[str]] = None
) -> Dict[str, Any]:

    conn = get_connection()

    follow_ups_json = json.dumps(follow_ups) if follow_ups else None
    steps_json = json.dumps(steps) if steps else None

    try:
        cursor = conn.cursor()

        msg_id = _insert_id(
            cursor,
            """
            INSERT INTO messages (
                conversation_id,
                role,
                content,
                intent,
                language,
                audio_text,
                is_demo_mode,
                steps,
                code_or_formula,
                everyday_example,
                practice_question,
                follow_ups
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                conversation_id,
                role,
                content,
                intent,
                language,
                audio_text,
                bool(is_demo_mode) if settings.use_postgres
                else (1 if is_demo_mode else 0),
                steps_json,
                code_or_formula,
                everyday_example,
                practice_question,
                follow_ups_json
            )
        )

        conn.commit()

    finally:
        conn.close()

    touch_conversation(conversation_id)

    return {
        "id": msg_id,
        "conversation_id": conversation_id,
        "role": role,
        "content": content,
        "intent": intent,
        "language": language,
        "audio_text": audio_text,
        "is_demo_mode": is_demo_mode,
        "steps": steps or [],
        "code_or_formula": code_or_formula,
        "everyday_example": everyday_example,
        "practice_question": practice_question,
        "follow_ups": follow_ups or [],
        "follow_up_suggestions": follow_ups or [],
        "created_at": datetime.now(timezone.utc).isoformat()
    }


def get_conversation_messages(
    conversation_id: str
) -> List[Dict[str, Any]]:

    conn = get_connection()

    try:
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            SELECT
                id,
                conversation_id,
                role,
                content,
                intent,
                language,
                audio_text,
                is_demo_mode,
                steps,
                code_or_formula,
                everyday_example,
                practice_question,
                follow_ups,
                created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        )

        rows = cursor.fetchall()

        result = []

        for row in rows:
            data = dict(row)

            data["is_demo_mode"] = bool(data["is_demo_mode"])

            if data.get("steps"):
                try:
                    data["steps"] = json.loads(data["steps"])
                except (ValueError, TypeError):
                    data["steps"] = []
            else:
                data["steps"] = []

            if data.get("follow_ups"):
                try:
                    data["follow_ups"] = json.loads(data["follow_ups"])
                except (ValueError, TypeError):
                    data["follow_ups"] = []
            else:
                data["follow_ups"] = []

            data["follow_up_suggestions"] = data["follow_ups"]
            result.append(data)

        return result

    finally:
        conn.close()


# ---------------------------------------------------------
# LEGACY SESSION SUPPORT
# ---------------------------------------------------------

def save_turn(
    session_id: str,
    role: str,
    content: str,
    intent: Optional[str] = None,
    language: Optional[str] = None
):
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            INSERT INTO conversation_history
                (session_id, role, content, intent, language)
            VALUES (?, ?, ?, ?, ?)
            """,
            (session_id, role, content, intent, language)
        )

        conn.commit()

    except Exception:
        if conn:
            conn.rollback()

    finally:
        if conn:
            conn.close()


def get_session_history(
    session_id: str,
    limit: int = 20
) -> List[Dict[str, Any]]:

    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        _execute(
            cursor,
            """
            SELECT role, content, intent, language, timestamp
            FROM conversation_history
            WHERE session_id = ?
            ORDER BY id ASC
            LIMIT ?
            """,
            (session_id, limit)
        )

        return [dict(row) for row in cursor.fetchall()]

    except Exception:
        return []

    finally:
        if conn:
            conn.close()
