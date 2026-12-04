import json
from bm25_search import bm25_search
from vector_search import vector_search




def hybrid_search(query, k=3, weight=0.4, fetch_k=20):
    """
    Combine BM25 and Vector Search using Weighted
    Reciprocal Rank Fusion (RRF).

    weight = 0.0 -> BM25 only
    weight = 0.5 -> Equal balance
    weight = 1.0 -> Vector only
    """

    if not 0 <= weight <= 1:
        raise ValueError("Weight must be between 0 and 1")

    # Get results from both search methods
    bm25_results = bm25_search(query, k=fetch_k)
    vector_results = vector_search(query, k=fetch_k)

    rrf_scores = {}
    result_data = {}

    # BM25 ranking contribution
    for rank, result in enumerate(bm25_results, start=1):

        key = (
            result["text"],
            json.dumps(result["metadata"], sort_keys=True, default=str)
        )

        score = (1 - weight) / (60 + rank)

        rrf_scores[key] = rrf_scores.get(key, 0) + score
        result_data[key] = result

    # Vector ranking contribution
    for rank, result in enumerate(vector_results, start=1):

        key = (
            result["text"],
            json.dumps(result["metadata"], sort_keys=True, default=str)
        )

        score = weight / (60 + rank)

        rrf_scores[key] = rrf_scores.get(key, 0) + score
        result_data[key] = result

    # Sort combined results
    sorted_keys = sorted(
        rrf_scores,
        key=lambda key: rrf_scores[key],
        reverse=True
    )

    final_results = []

    for key in sorted_keys[:k]:

        result = result_data[key].copy()

        result["rrf_score"] = rrf_scores[key]

        final_results.append(result)

    return final_results


if __name__ == "__main__":

    query = "What is the status of leave ID L204?"

    results = hybrid_search(
        query,
        k=3,
        weight=0.5
    )

    print("\nHYBRID SEARCH RESULTS")
    print("=" * 50)

    for i, result in enumerate(results, 1):

        print(f"\nResult {i}")
        print("RRF Score:", result["rrf_score"])
        print("Text:", result["text"][:300])
        print("Metadata:", result["metadata"])
