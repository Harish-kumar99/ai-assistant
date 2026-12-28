from chatbot.ollama_client import get_ai_response
from chatbot.config import TEMPERATURE
from chatbot.database import initialize_database
from chatbot.conversation_manager import (
    create_conversation,
    get_conversation,
    delete_conversation,
    list_conversations,
    get_active_conversation,
    add_message,
    get_messages,
    reset_conversation
)
from chatbot.logger import logger
from chatbot.document_ingestion import ingest_pdf
from chatbot.vector_store import collection
from chatbot.rag import ask_question

def get_user_input():
    return input("You: ")

def run_chatbot():
    initialize_database()

    # Ingest PDF only if the vector store is empty
    if collection.count() == 0:
        logger.info("No documents found. Starting PDF ingestion.")
        ingest_pdf("sample.pdf")
    else:
        logger.info("Document already exists in vector store.")

    active_conversation_id = create_conversation()

    logger.info("Active conversation: %s", active_conversation_id)
    print("Hi, I'm your AI assistant. How can I help you?")

    while True:
        user_message = get_user_input()

        active_conversation = get_active_conversation(
            active_conversation_id
        )
        messages = get_messages(active_conversation)

        if user_message.lower() == "exit":
            print("Goodbye!")
            break

        if user_message.lower() == "reset":
            reset_conversation(active_conversation)
            logger.info("Conversation reset")
            print("Hi, I'm your AI assistant. How can I help you?")
            continue

        if user_message.lower() == "new":
            active_conversation_id = create_conversation()
            print(f"Started new conversation (ID: {active_conversation_id})")
            continue

        if user_message.lower() == "list":
            all_conversations = list_conversations()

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

                conversation = get_conversation(conversation_id)

                if conversation is None:
                    print(f"Conversation {conversation_id} not found!")
                else:
                    active_conversation_id = conversation_id
                    print(f"Switched to conversation {conversation_id}")

            except (ValueError, IndexError):
                print("Invalid command. Use: switch <conversation_id>")

            continue

        if user_message.lower().startswith("delete "):
            try:
                conversation_id = int(user_message.split()[1])

                if conversation_id == active_conversation_id:
                    print("You cannot delete the active conversation. Switch first.")
                elif delete_conversation(conversation_id):
                    print(f"Conversation {conversation_id} deleted successfully!")
                else:
                    print(f"Conversation {conversation_id} not found!")

            except (ValueError, IndexError):
                print("Invalid command. Use: delete <conversation_id>")

            continue

        if user_message.lower().startswith("rag "):
            question = user_message[4:].strip()

            if not question:
                print("Please provide a question.")
                continue

            # Save user's question
            add_message(active_conversation, "user", question)

            # Generate RAG response
            conversation_history = [
                message for message in messages
                if message["role"] != "system"
            ]

            assistant_message = ask_question(question, conversation_history)

            if assistant_message is None:
                continue

            # Save assistant's response
            add_message(active_conversation, "assistant", assistant_message)
            continue

        add_message(active_conversation, "user", user_message)
        assistant_message = get_ai_response(messages, temperature=TEMPERATURE)

        if assistant_message is None:
            continue

        add_message(active_conversation, "assistant", assistant_message)
