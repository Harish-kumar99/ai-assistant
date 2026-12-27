import ollama
from chatbot.vector_store import store_embedding


def generate_embedding(text):
    response = ollama.embed(
        model="nomic-embed-text",
        input=text
    )

    return response["embeddings"][0]


if __name__ == "__main__":
    from chatbot.pdf_reader import extract_text_from_pdf
    from chatbot.text_chunker import chunk_text

    text = extract_text_from_pdf("sample.pdf")
    chunks = chunk_text(text)

    embeddings = []

    for index, chunk in enumerate(chunks, start=1):
        embedding = generate_embedding(chunk)
        embeddings.append(embedding)
        store_embedding(index, chunk, embedding)
        print(f"Generated and stored embedding for chunk {index}")

    print("\nTotal embeddings:", len(embeddings))
    print("Dimensions per embedding:", len(embeddings[0]))