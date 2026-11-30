"""
Persistent SQLite Database Storage for KuralAI
Handles users, authentication credentials, conversation threads, and chat messages.
"""
import sqlite3
import json
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from ..config import settings

def get_connection():
    conn = sqlite3.connect(settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            hashed_password TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Conversations Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # 3. Messages Table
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
            FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
    """)

    # Safe migration: ensure steps column exists if table was already created
    try:
        cursor.execute("ALTER TABLE messages ADD COLUMN steps TEXT")
    except Exception:
        pass

    # 4. Legacy session storage table (retained for backward compatibility)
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
    conn.close()

# --- USER CRUD ---

def create_user(email: str, name: str, hashed_password: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (email, name, hashed_password) VALUES (?, ?, ?)",
            (email.strip().lower(), name.strip(), hashed_password)
        )
        conn.commit()
        user_id = cursor.lastrowid
        return {
            "id": user_id,
            "email": email.strip().lower(),
            "name": name.strip(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, email, name, hashed_password, created_at FROM users WHERE email = ?", (email.strip().lower(),))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, email, name, created_at FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

# --- CONVERSATION CRUD ---

def create_conversation(user_id: int, title: str = "New Conversation", conv_id: Optional[str] = None) -> Dict[str, Any]:
    c_id = conv_id or f"conv_{uuid.uuid4().hex[:12]}"
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()
    cursor.execute(
        "INSERT INTO conversations (id, user_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (c_id, user_id, title, now, now)
    )
    conn.commit()
    conn.close()
    return {
        "id": c_id,
        "user_id": user_id,
        "title": title,
        "created_at": now,
        "updated_at": now,
        "message_count": 0
    }

def list_user_conversations(user_id: int, search_query: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    if search_query and search_query.strip():
        term = f"%{search_query.strip()}%"
        query = """
            SELECT c.id, c.user_id, c.title, c.created_at, c.updated_at,
                   COUNT(m.id) as message_count,
                   MAX(m.created_at) as last_message_at
            FROM conversations c
            LEFT JOIN messages m ON c.id = m.conversation_id
            WHERE c.user_id = ? AND (c.title LIKE ? OR m.content LIKE ?)
            GROUP BY c.id
            ORDER BY c.updated_at DESC
        """
        cursor.execute(query, (user_id, term, term))
    else:
        query = """
            SELECT c.id, c.user_id, c.title, c.created_at, c.updated_at,
                   COUNT(m.id) as message_count,
                   MAX(m.created_at) as last_message_at
            FROM conversations c
            LEFT JOIN messages m ON c.id = m.conversation_id
            WHERE c.user_id = ?
            GROUP BY c.id
            ORDER BY c.updated_at DESC
        """
        cursor.execute(query, (user_id,))

    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_conversation(conv_id: str, user_id: int) -> Optional[Dict[str, Any]]:
    """Enforces ownership check: returns conversation only if it belongs to user_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, user_id, title, created_at, updated_at FROM conversations WHERE id = ? AND user_id = ?",
        (conv_id, user_id)
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def rename_conversation(conv_id: str, user_id: int, new_title: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()
    cursor.execute(
        "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ? AND user_id = ?",
        (new_title.strip(), now, conv_id, user_id)
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

def touch_conversation(conv_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()
    cursor.execute("UPDATE conversations SET updated_at = ? WHERE id = ?", (now, conv_id))
    conn.commit()
    conn.close()

def delete_conversation(conv_id: str, user_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM conversations WHERE id = ? AND user_id = ?", (conv_id, user_id))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0

# --- MESSAGES CRUD ---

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
    cursor = conn.cursor()
    follow_ups_json = json.dumps(follow_ups) if follow_ups else None
    steps_json = json.dumps(steps) if steps else None
    cursor.execute("""
        INSERT INTO messages (
            conversation_id, role, content, intent, language,
            audio_text, is_demo_mode, steps, code_or_formula, everyday_example,
            practice_question, follow_ups
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        conversation_id, role, content, intent, language,
        audio_text, 1 if is_demo_mode else 0, steps_json, code_or_formula,
        everyday_example, practice_question, follow_ups_json
    ))
    conn.commit()
    msg_id = cursor.lastrowid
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

def get_conversation_messages(conversation_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, conversation_id, role, content, intent, language,
               audio_text, is_demo_mode, steps, code_or_formula, everyday_example,
               practice_question, follow_ups, created_at
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,))
    rows = cursor.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["is_demo_mode"] = bool(d["is_demo_mode"])
        if d.get("steps"):
            try:
                d["steps"] = json.loads(d["steps"])
            except Exception:
                d["steps"] = []
        else:
            d["steps"] = []

        if d.get("follow_ups"):
            try:
                d["follow_ups"] = json.loads(d["follow_ups"])
            except Exception:
                d["follow_ups"] = []
        else:
            d["follow_ups"] = []
        d["follow_up_suggestions"] = d["follow_ups"]
        result.append(d)
    return result

# --- LEGACY SUPPORT ---

def save_turn(session_id: str, role: str, content: str, intent: Optional[str] = None, language: Optional[str] = None):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO conversation_history (session_id, role, content, intent, language) VALUES (?, ?, ?, ?, ?)",
            (session_id, role, content, intent, language)
        )
        conn.commit()
        conn.close()
    except Exception:
        pass

def get_session_history(session_id: str, limit: int = 20) -> List[Dict[str, Any]]:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT role, content, intent, language, timestamp FROM conversation_history WHERE session_id = ? ORDER BY id ASC LIMIT ?",
            (session_id, limit)
        )
        rows = cursor.fetchall()
        conn.close()
        return [dict(r) for r in rows]
    except Exception:
        return []
