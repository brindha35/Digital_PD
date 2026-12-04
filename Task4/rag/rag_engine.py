
import json
import re
from pathlib import Path
from collections import Counter

# Existing Task3 chunks location
CHUNKS_PATH = (
    Path(__file__).resolve().parents[2]
    / "Task3"
    / "output"
    / "chunks.json"
)


def load_chunks():
    """Load existing policy document chunks."""

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            f"Chunks file not found: {CHUNKS_PATH}"
        )

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    return chunks


def tokenize(text):
    """Convert text into lowercase words."""

    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


def search_policy(question, top_k=3):
    """Search relevant policy chunks using keyword matching."""

    chunks = load_chunks()
    question_words = set(tokenize(question))

    results = []

    for chunk in chunks:
        content = chunk.get("text", "")
        metadata = chunk.get("metadata", {})

        content_words = tokenize(content)
        word_counts = Counter(content_words)

        score = sum(
            word_counts[word]
            for word in question_words
        )

        if score > 0:
            results.append({
                "text": content,
                "score": score,
                "source": metadata.get("source", "Unknown"),
                "page": metadata.get("page", "Unknown")
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


def get_policy_context(question):
    """Return policy context and source information."""

    results = search_policy(question)

    if not results:
        return {
            "context": "",
            "sources": []
        }

    context = "\n\n".join(
        item["text"] for item in results
    )

    sources = [
        {
            "source": item["source"],
            "page": item["page"]
        }
        for item in results
    ]

    return {
        "context": context,
        "sources": sources
    }


if __name__ == "__main__":

    question = "What is the company leave policy?"

    result = get_policy_context(question)

    print("Policy Context:")
    print(result["context"][:1500])

    print("\nSources:")
    for source in result["sources"]:
        print(source)
