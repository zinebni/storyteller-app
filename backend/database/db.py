"""
backend/database/db.py
---------------------------------------------------------------------
Simple SQLite database module using Python's built-in `sqlite3`.
Stores kids stories, VoiceDesign prompts, and generated audio filenames.
"""

import sqlite3
from typing import Any, Dict, List, Optional
from backend.common.config import AUDIO_DIR, DB_PATH


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection that returns rows as dictionary-like objects."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the `stories` table if it does not exist yet."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS stories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                topic TEXT NOT NULL,
                age_group TEXT NOT NULL DEFAULT '4-7 years',
                language TEXT NOT NULL DEFAULT 'English',
                story_text TEXT NOT NULL,
                voice_prompt TEXT DEFAULT '',
                audio_filename TEXT DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def create_story(
    title: str,
    topic: str,
    age_group: str,
    language: str,
    story_text: str,
    voice_prompt: str = "",
) -> Dict[str, Any]:
    """Insert a newly created kids story into SQLite and return it."""
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO stories (title, topic, age_group, language, story_text, voice_prompt)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, topic, age_group, language, story_text, voice_prompt),
        )
        conn.commit()
        story_id = cursor.lastrowid
    return get_story(story_id)  # type: ignore[return-value]


def list_stories() -> List[Dict[str, Any]]:
    """Return all saved stories ordered from newest to oldest."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM stories ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


def get_story(story_id: int) -> Optional[Dict[str, Any]]:
    """Fetch a single story by its ID, or None if not found."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM stories WHERE id = ?", (story_id,)).fetchone()
    return dict(row) if row else None


def update_story_text(story_id: int, title: str, story_text: str) -> Optional[Dict[str, Any]]:
    """Allow parent/kid to edit a story's title or text before generating voice."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE stories SET title = ?, story_text = ? WHERE id = ?",
            (title, story_text, story_id),
        )
        conn.commit()
    return get_story(story_id)


def update_story_audio(
    story_id: int,
    voice_prompt: str,
    audio_filename: str,
) -> Optional[Dict[str, Any]]:
    """Save the VoiceDesign description and generated .wav filename for a story."""
    # Delete old audio file if we are regenerating voice for an existing story
    existing = get_story(story_id)
    if existing and existing.get("audio_filename"):
        old_file = AUDIO_DIR / existing["audio_filename"]
        if old_file.exists() and old_file.name != audio_filename:
            old_file.unlink(missing_ok=True)

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE stories
            SET voice_prompt = ?, audio_filename = ?
            WHERE id = ?
            """,
            (voice_prompt, audio_filename, story_id),
        )
        conn.commit()
    return get_story(story_id)


def delete_story(story_id: int) -> bool:
    """Delete a story from SQLite and remove its .wav file from disk."""
    existing = get_story(story_id)
    if not existing:
        return False

    if existing.get("audio_filename"):
        wav_path = AUDIO_DIR / existing["audio_filename"]
        wav_path.unlink(missing_ok=True)

    with get_connection() as conn:
        conn.execute("DELETE FROM stories WHERE id = ?", (story_id,))
        conn.commit()
    return True
