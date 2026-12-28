
from chatbot.embedding import generate_embedding
from chatbot.vector_store import search_similar_chunks
from chatbot.ollama_client import get_ai_response
from chatbot.config import RAG_DISTANCE_THRESHOLD, RAG_RETRIEVAL_LIMIT


ACKNOWLEDGEMENTS = {
    "ok", "okay", "cool", "thanks", "thank you",
    "got it", "great", "nice", "understood",
    "perfect", "awesome", "sure"
}


def ask_question(question, conversation_history=None, stream_callback=None):

        # Handle simple conversational acknowledgements
    normalized_question = question.lower().strip().rstrip("!.,")

    if normalized_question in ACKNOWLEDGEMENTS:
        return "Glad I could help!"

    # 1. Get the previous user question for follow-up context
    previous_user_question = None

    if conversation_history:
        previous_user_messages = [
            message["content"]
            for message in conversation_history
            if message["role"] == "user"
        ]

        if previous_user_messages:
            previous_user_question = previous_user_messages[-1]

    # 2. Build the search query
    search_query = question

    if previous_user_question:
        search_query = f"{previous_user_question} {question}"

    query_embedding = generate_embedding(search_query)

    # 3. Retrieve relevant PDF chunks
    results = search_similar_chunks(
        query_embedding,
        limit=RAG_RETRIEVAL_LIMIT
    )

    distances = results["distances"][0]

    if not distances or distances[0] > RAG_DISTANCE_THRESHOLD:
        print("I couldn't find relevant information in the document.")
        return

    retrieved_chunks = results["documents"][0]

    # 4. Combine retrieved chunks
    context = "\n\n".join(
        f"Document section {index + 1}:\n{chunk}"
        for index, chunk in enumerate(retrieved_chunks)
    )

    # 5. Prepare messages for Gemma
    messages = [
        {
            "role": "system",
            "content": (
                "You are a document-based AI assistant. "
                "Answer using only the provided document context. "
                "Use the previous question only to understand the topic "
                "of the current follow-up question. "
                "Always answer the current question, not the previous one. "
                "Do not repeat previous answers. "
                "When asked to list types, categories, or steps, "
                "include all relevant items found in the context. "
                "Do not use general knowledge to fill gaps. "
                "If the answer is unavailable in the document, say so."
            )
        }
    ]

    # 6. Add contextual information without previous assistant answers
    conversation_context = ""

    if previous_user_question:
        conversation_context = (
            f"Previous user question: {previous_user_question}\n"
        )

    messages.append({
        "role": "user",
        "content": f"""
{conversation_context}

Document context:
{context}

Current question:
{question}

Answer the current question using the document context.
"""
    })

    # 7. Generate answer
    return get_ai_response(messages)


if __name__ == "__main__":
    question = "What is machine learning?"

    print("\nAnswer:")
    ask_question(question)
