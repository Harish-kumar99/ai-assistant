from chatbot.config import SYSTEM_PROMPT
from chatbot.database import (
    create_conversation as db_create_conversation,
    save_message,
    get_messages as db_get_messages,
    get_all_conversations,
    delete_conversation as db_delete_conversation,
    clear_messages
)

def create_conversation():
    conversation_id = db_create_conversation()

    save_message(conversation_id, "system", SYSTEM_PROMPT)

    return conversation_id

def get_conversation(conversation_id):
    conversations = get_all_conversations()

    for conversation in conversations:
        if conversation["id"] == conversation_id:
            return {
                "id": conversation_id,
                "messages": db_get_messages(conversation_id)
            }

    return None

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
