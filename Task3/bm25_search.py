
import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

# Load existing chunks
CHUNKS_PATH = Path("output/chunks.json")

with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
    chunks = json.load(file)


def tokenize(text):
    """Convert text into searchable keywords."""
    return re.findall(r"[a-zA-Z0-9-]+", text.lower())


# Build BM25 index using all chunks
tokenized_chunks = [
    tokenize(chunk["text"])
    for chunk in chunks
]

bm25 = BM25Okapi(tokenized_chunks)


def bm25_search(query, k=3):
    """Search relevant chunks using BM25."""
    query_tokens = tokenize(query)

    scores = bm25.get_scores(query_tokens)

    top_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:k]

    results = []

    for index in top_indices:
        results.append({
            "text": chunks[index]["text"],
            "metadata": chunks[index].get("metadata", {}),
            "score": float(scores[index])
        })

    return results


if __name__ == "__main__":
    results = bm25_search("HR-204", k=3)

    for i, result in enumerate(results, 1):
        print(f"\nResult {i}")
        print("Score:", result["score"])
        print("Text:", result["text"][:300])
        print("Metadata:", result["metadata"])
