
from bm25_search import bm25_search
from vector_search import vector_search


def hybrid_search(query, k=20, alpha=0.5):
    """
    Combine BM25 and Vector search using Reciprocal Rank Fusion.
    """

    bm25_results = bm25_search(query, k=k)
    vector_results = vector_search(query, k=k)

    combined = {}

    # BM25 ranking
    for rank, result in enumerate(bm25_results, start=1):
        key = result["text"]

        if key not in combined:
            combined[key] = result.copy()
            combined[key]["hybrid_score"] = 0.0

        combined[key]["hybrid_score"] += alpha / (60 + rank)

    # Vector ranking
    for rank, result in enumerate(vector_results, start=1):
        key = result["text"]

        if key not in combined:
            combined[key] = result.copy()
            combined[key]["hybrid_score"] = 0.0

        combined[key]["hybrid_score"] += (1 - alpha) / (60 + rank)

    ranked_results = sorted(
        combined.values(),
        key=lambda x: x["hybrid_score"],
        reverse=True
    )

    return ranked_results[:k]


if __name__ == "__main__":
    results = hybrid_search(
        "What is the company leave policy?",
        k=20
    )

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Hybrid Score:", result["hybrid_score"])
        print("Text:", result["text"][:250])
