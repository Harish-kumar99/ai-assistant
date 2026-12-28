
from chatbot.embedding import generate_embedding
from chatbot.vector_store import search_similar_chunks
from chatbot.ollama_client import get_ai_response
from chatbot.config import RAG_DISTANCE_THRESHOLD, RAG_RETRIEVAL_LIMIT


def ask_question(question, conversation_history=None):
    # 1. Convert question into an embedding
    query_embedding = generate_embedding(question)

    # 2. Retrieve relevant PDF chunks
    results = search_similar_chunks(query_embedding, limit=RAG_RETRIEVAL_LIMIT)
    
    # Check relevance using distance
    distances = results["distances"][0]

    if not distances or distances[0] > RAG_DISTANCE_THRESHOLD :
        print("I couldn't find relevant information in the document.")
        return

    retrieved_chunks = results["documents"][0]

    # 3. Combine retrieved chunks into context
    context = "\n\n".join(
        f"Document section {index + 1}:\n{chunk}"
        for index, chunk in enumerate(retrieved_chunks)
    )

    # 4. Prepare prompt for Gemma
    messages = [
        {
            "role": "system",
            "content": (
                "You are a document-based AI assistant. "
                "Answer using only the provided document context and conversation history. "
                "Use conversation history to understand follow-up questions. "
                "Include all relevant information from the provided context. "
                "Do not skip items when listing categories, types, or steps. "
                "If the answer is not available in the document, say so."
            )
        }
    ]

    # Add previous conversation messages
    if conversation_history:
        messages.extend(conversation_history)

    # Add current question with retrieved context
    messages.append({
        "role": "user",
        "content": f"""
        Context:
        {context}

        Question:
        {question}
        """
    })

    # 5. Generate answer
    return get_ai_response(messages)


if __name__ == "__main__":
    question = "What is machine learning?"

    print("\nAnswer:")
    ask_question(question)