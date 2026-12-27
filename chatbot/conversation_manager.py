from chatbot.config import SYSTEM_PROMPT

def create_conversation(conversations, conversation_id):
    conversations[conversation_id] = {
        "id": conversation_id,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]
    }

    return conversations[conversation_id]

def get_conversation(conversations, conversation_id):
    return conversations.get(conversation_id)

def delete_conversation(conversations, conversation_id):
    if conversation_id in conversations:
        del conversations[conversation_id]
        return True

    return False

def list_conversations(conversations):
    return list(conversations.values())

def set_active_conversation(conversation_id):
    return conversation_id

def get_active_conversation(conversations, active_conversation_id):
    return get_conversation(conversations, active_conversation_id)

def add_message(conversation, role, content):
    conversation["messages"].append({
        "role": role,
        "content": content
    })

def get_messages(conversation):
    return conversation["messages"]

def get_next_conversation_id(conversations):
    if not conversations:
        return 1

    return max(conversations.keys()) + 1
