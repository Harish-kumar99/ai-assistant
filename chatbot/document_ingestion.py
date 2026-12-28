
from chatbot.pdf_reader import extract_text_from_pdf
from chatbot.text_chunker import chunk_text
from chatbot.embedding import generate_embedding
from chatbot.vector_store import store_embedding


def ingest_pdf(file_path):
    # 1. Extract text from PDF
    text = extract_text_from_pdf(file_path)

    # 2. Split text into chunks
    chunks = chunk_text(text)

    print(f"Total chunks: {len(chunks)}")

    # 3. Generate and store embeddings
    for index, chunk in enumerate(chunks, start=1):
        embedding = generate_embedding(chunk)

        store_embedding(f"{file_path}-{index}", chunk, embedding)

        print(f"Stored chunk {index}")

    print("Document ingestion completed successfully!")


if __name__ == "__main__":
    ingest_pdf("sample.pdf")