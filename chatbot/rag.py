
from chatbot.embedding import generate_embedding
from chatbot.vector_store import search_similar_chunks
from chatbot.ollama_client import get_ai_response


def ask_question(question):
    # 1. Convert question into an embedding
    query_embedding = generate_embedding(question)

    # 2. Retrieve relevant PDF chunks
    results = search_similar_chunks(query_embedding, limit=3)

    retrieved_chunks = results["documents"][0]

    # 3. Combine retrieved chunks into context
    context = "\n\n".join(retrieved_chunks)

    # 4. Prepare prompt for Gemma
    messages = [
        {
            "role": "system",
            "content": (
                "Answer the user's question using only the provided context. "
                "If the answer is not present in the context, say you could "
                "not find it in the document."
            )
        },
        {
            "role": "user",
            "content": f"""
            Context: {context}
            Question: {question}
            """
        }
    ]

    # 5. Generate answer
    return get_ai_response(messages)


if __name__ == "__main__":
    question = "What is the capital of Japan?"

    print("\nAnswer:")
    ask_question(question)