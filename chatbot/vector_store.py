import chromadb

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="documents"
)


def store_embedding(chunk_id, text, embedding):
    collection.upsert(
        ids=[str(chunk_id)],
        documents=[text],
        embeddings=[embedding]
    )


def search_similar_chunks(query_embedding, limit=3):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=limit
    )

    return results

def delete_embeddings(chunk_ids):
    collection.delete(ids=[str(chunk_id) for chunk_id in chunk_ids])


if __name__ == "__main__":
    from chatbot.embedding import generate_embedding

    query = "What are Embeddings?"

    query_embedding = generate_embedding(query)

    results = search_similar_chunks(query_embedding, limit=3)

    for document in results["documents"][0]:
        print("\nRetrieved chunk:")
        print(document)