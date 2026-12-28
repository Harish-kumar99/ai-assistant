import sqlite3
from contextlib import closing
from chatbot.logger import logger

def create_tables():
    with closing(get_db_connection()) as connection:
        with connection:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mode TEXT NOT NULL DEFAULT 'Normal Chat'
                        CHECK(mode IN ('Normal Chat', 'Document Q&A')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Add mode column to existing databases if it doesn't exist
            cursor.execute("PRAGMA table_info(conversations)")
            columns = [column[1] for column in cursor.fetchall()]

            if "mode" not in columns:
                cursor.execute("""
                    ALTER TABLE conversations
                    ADD COLUMN mode TEXT NOT NULL DEFAULT 'Normal Chat'
                """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id INTEGER NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('system', 'user', 'assistant')),
                    content TEXT NOT NULL CHECK(length(trim(content)) > 0),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id)
                        REFERENCES conversations(id) ON DELETE CASCADE
                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
                ON messages(conversation_id)
            """)

def get_db_connection():
    connection = sqlite3.connect("chatbot.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database():
    create_tables()
    logger.info("Database initialized successfully")

def create_conversation(mode):
    with closing(get_db_connection()) as connection:
        with connection:
            cursor = connection.cursor()

            cursor.execute(
                "INSERT INTO conversations (mode) VALUES (?)",
                (mode,)
            )

            conversation_id = cursor.lastrowid

        return conversation_id

def save_message(conversation_id, role, content):
    
    if role not in ("system", "user", "assistant"):
        raise ValueError("Invalid message role")

    if not content or not content.strip():
        raise ValueError("Message content cannot be empty")

    with closing(get_db_connection()) as connection:
        with connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO messages (conversation_id, role, content)
                VALUES (?, ?, ?)
                """,
                (conversation_id, role, content)
            )

def get_messages(conversation_id):
    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT role, content
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        )

        messages = cursor.fetchall()

        return [
            {
                "role": role,
                "content": content
            }
            for role, content in messages
        ]

def get_all_conversations():
    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, mode, created_at
            FROM conversations
            ORDER BY id ASC
            """
        )

        conversations = cursor.fetchall()

        return [
        {
            "id": conversation_id,
            "mode": mode,
            "created_at": created_at
        }
        for conversation_id, mode, created_at in conversations
]

def delete_conversation(conversation_id):
    with closing(get_db_connection()) as connection:
        with connection:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM conversations WHERE id = ?",
                (conversation_id,)
            )

            deleted = cursor.rowcount > 0

        return deleted

def clear_messages(conversation_id):
    with closing(get_db_connection()) as connection:
        with connection:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM messages WHERE conversation_id = ?",
                (conversation_id,)
            )

def get_conversation(conversation_id):
    with closing(get_db_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id, mode FROM conversations WHERE id = ?",
            (conversation_id,)
        )

        return cursor.fetchone()