import sqlite3

def create_tables():
    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    )
    """)

    connection.commit()
    connection.close()

def get_db_connection():
    connection = sqlite3.connect("chatbot.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database():
    create_tables()
    print("Database initialized successfully!")

def create_conversation():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("INSERT INTO conversations DEFAULT VALUES")

    connection.commit()

    conversation_id = cursor.lastrowid

    connection.close()

    return conversation_id

def save_message(conversation_id, role, content):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO messages (conversation_id, role, content)
        VALUES (?, ?, ?)
        """,
        (conversation_id, role, content)
    )

    connection.commit()
    connection.close()

def get_messages(conversation_id):
    connection = get_db_connection()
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

    connection.close()

    return [
        {
            "role": role,
            "content": content
        }
        for role, content in messages
    ]

def get_all_conversations():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, created_at
        FROM conversations
        ORDER BY id ASC
        """
    )

    conversations = cursor.fetchall()

    connection.close()

    return [
        {
            "id": conversation_id,
            "created_at": created_at
        }
        for conversation_id, created_at in conversations
    ]

def delete_conversation(conversation_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM conversations WHERE id = ?",
        (conversation_id,)
    )

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted

def migrate_messages_table():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE messages_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
    INSERT INTO messages_new (
        id,
        conversation_id,
        role,
        content,
        created_at
    )
    SELECT
        id,
        conversation_id,
        role,
        content,
        created_at
    FROM messages
    """)

    cursor.execute("DROP TABLE messages")

    cursor.execute("ALTER TABLE messages_new RENAME TO messages")

    connection.commit()
    connection.close()

def clear_messages(conversation_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM messages WHERE conversation_id = ?",
        (conversation_id,)
    )

    connection.commit()
    connection.close()


if __name__ == "__main__":
    migrate_messages_table()
    print("Messages table migrated successfully!")