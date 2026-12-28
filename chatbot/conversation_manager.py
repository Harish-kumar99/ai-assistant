from chatbot.config import SYSTEM_PROMPT
from chatbot.database import (
    create_conversation as db_create_conversation,
    save_message,
    get_messages as db_get_messages,
    get_all_conversations,
    delete_conversation as db_delete_conversation,
    clear_messages,
    get_conversation as db_get_conversation,
)

def create_conversation(mode):
    conversation_id = db_create_conversation(mode)
    save_message(conversation_id, "system", SYSTEM_PROMPT)
    return conversation_id

def get_conversation(conversation_id):
    conversation = db_get_conversation(conversation_id)

    if conversation is None:
        return None

    return {
        "id": conversation[0],
        "mode": conversation[1],
        "messages": db_get_messages(conversation_id)
    }

def delete_conversation(conversation_id):
    return db_delete_conversation(conversation_id)

def list_conversations():
    return get_all_conversations()

def get_active_conversation(active_conversation_id):
    return get_conversation(active_conversation_id)

def add_message(conversation, role, content):
    save_message(conversation["id"], role, content)

    conversation["messages"].append({
        "role": role,
        "content": content
    })

def reset_conversation(conversation):
    clear_messages(conversation["id"])

    save_message(
        conversation["id"],
        "system",
        SYSTEM_PROMPT
    )

    conversation["messages"] = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

def get_messages(conversation):
    return conversation["messages"]

def get_next_conversation_id(conversations):
    if not conversations:
        return 1

    return max(conversations.keys()) + 1
