
import json
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Load existing chunks
CHUNKS_PATH = Path("output/chunks.json")

with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
    chunks = json.load(file)

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Create ChromaDB persistent client
client = chromadb.PersistentClient(path="output/chroma_db")

collection = client.get_or_create_collection(
    name="enterprise_documents"
)

# Build vector index only if empty
if collection.count() == 0:
    print("Creating vector index...")

    batch_size = 50

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]

        ids = [str(i) for i in range(start, start + len(batch))]
        documents = [item["text"] for item in batch]
        metadatas = [item["metadata"] for item in batch]

        embeddings = model.encode(documents).tolist()

        collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings
        )

    print("Vector index created!")

def vector_search(query, k=3):
    """Search relevant chunks using vector similarity."""

    query_embedding = model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(k, collection.count())
    )

    output = []

    for i in range(len(results["documents"][0])):
        output.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return output


if __name__ == "__main__":
    results = vector_search(
        "What is the company leave policy?",
        k=3
    )

    for i, result in enumerate(results, 1):
        print(f"\nResult {i}")
        print("Distance:", result["distance"])
        print("Text:", result["text"][:300])
        print("Metadata:", result["metadata"])
