from chatbot.ollama_client import get_ai_response
from chatbot.config import TEMPERATURE, SYSTEM_PROMPT
from chatbot.conversation_manager import (
    create_conversation,
    get_conversation,
    delete_conversation,
    list_conversations,
    set_active_conversation,
    get_active_conversation,
    add_message,
    get_messages,
    get_next_conversation_id
)

def get_user_input():
    return input("You: ")

def run_chatbot():
    conversations = {}
    create_conversation(conversations, 1)
    active_conversation_id = set_active_conversation(1)
    print(f"Active conversation: {active_conversation_id}")
    print("Hi, I'm your AI assistant. How can I help you?")

    while True:
        user_message = get_user_input()

        active_conversation = get_active_conversation(
            conversations,
            active_conversation_id
        )
        messages = get_messages(active_conversation)

        if user_message.lower() == "exit":
            print("Goodbye!")
            break

        if user_message.lower() == "reset":
            active_conversation["messages"] = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ]
            print("Conversation reset!")
            print("Hi, I'm your AI assistant. How can I help you?")
            continue

        if user_message.lower() == "new":
            new_id = get_next_conversation_id(conversations)
            create_conversation(conversations, new_id)
            active_conversation_id = set_active_conversation(new_id)
            print(f"Started new conversation (ID: {new_id})")
            continue

        if user_message.lower() == "list":
            all_conversations = list_conversations(conversations)

            for conversation in all_conversations:
                conversation_id = conversation["id"]

                if conversation_id == active_conversation_id:
                    print(f"ID: {conversation_id} (Active)")
                else:
                    print(f"ID: {conversation_id}")

            continue

        if user_message.lower().startswith("switch "):
            try:
                conversation_id = int(user_message.split()[1])

                conversation = get_conversation(conversations, conversation_id)

                if conversation is None:
                    print(f"Conversation {conversation_id} not found!")
                else:
                    active_conversation_id = set_active_conversation(conversation_id)
                    print(f"Switched to conversation {conversation_id}")

            except (ValueError, IndexError):
                print("Invalid command. Use: switch <conversation_id>")

            continue

        if user_message.lower().startswith("delete "):
            try:
                conversation_id = int(user_message.split()[1])

                if conversation_id == active_conversation_id:
                    print("You cannot delete the active conversation. Switch first.")
                elif delete_conversation(conversations, conversation_id):
                    print(f"Conversation {conversation_id} deleted successfully!")
                else:
                    print(f"Conversation {conversation_id} not found!")

            except (ValueError, IndexError):
                print("Invalid command. Use: delete <conversation_id>")

            continue


        add_message(active_conversation, "user", user_message)
        assistant_message = get_ai_response(messages, temperature=TEMPERATURE)

        if assistant_message is None:
            messages.pop()
            continue

        add_message(active_conversation, "assistant", assistant_message)
