"""
Lightweight SQLite Session Storage for KuralAI
Persists conversation turns and sessions locally.
"""
import sqlite3
from typing import List, Dict, Any, Optional
from ..config import settings

def init_db():
    conn = sqlite3.connect(settings.DATABASE_PATH)
    cursor = conn.cursor()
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

def save_turn(session_id: str, role: str, content: str, intent: Optional[str] = None, language: Optional[str] = None):
    try:
        conn = sqlite3.connect(settings.DATABASE_PATH)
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
        conn = sqlite3.connect(settings.DATABASE_PATH)
        conn.row_factory = sqlite3.Row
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
