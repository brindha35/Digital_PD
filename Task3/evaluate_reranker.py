
import time

from hybrid_search import hybrid_search
from reranker import rerank_documents


# 10 evaluation questions
QUESTIONS = [
    {
        "question": "What is the company leave policy?",
        "answer_keyword": "leave"
    },
    {
        "question": "How many annual leave days are employees entitled to?",
        "answer_keyword": "annual"
    },
    {
        "question": "What is the sick leave policy?",
        "answer_keyword": "sick"
    },
    {
        "question": "How should employees apply for leave?",
        "answer_keyword": "leave"
    },
    {
        "question": "When is a leave request considered approved?",
        "answer_keyword": "confirmation"
    },
    {
        "question": "What is the employee attendance policy?",
        "answer_keyword": "attendance"
    },
    {
        "question": "What are the working hours of employees?",
        "answer_keyword": "hours"
    },
    {
        "question": "What is the work from home policy?",
        "answer_keyword": "work"
    },
    {
        "question": "How are employee records maintained?",
        "answer_keyword": "employee"
    },
    {
        "question": "What are the rules for requesting leave?",
        "answer_keyword": "leave"
    }
]


def find_correct_rank(results, keyword):
    for rank, result in enumerate(results, start=1):
        text = result["text"].lower()

        if keyword.lower() in text:
            return rank

    return None


def evaluate():

    before_ranks = []
    after_ranks = []
    latencies = []

    print("\nCROSS-ENCODER RERANKER EVALUATION")
    print("=" * 60)

    for index, item in enumerate(QUESTIONS, start=1):

        query = item["question"]
        keyword = item["answer_keyword"]

        # Retrieve top 20 using hybrid search
        retrieved = hybrid_search(query, k=20)

        # Find rank before reranking
        before_rank = find_correct_rank(retrieved, keyword)

        # Measure reranking latency
        start_time = time.perf_counter()

        reranked = rerank_documents(
            query,
            retrieved,
            top_k=5
        )

        latency = (time.perf_counter() - start_time) * 1000

        # Find rank after reranking
        after_rank = find_correct_rank(reranked, keyword)

        if before_rank is not None:
            before_ranks.append(before_rank)

        if after_rank is not None:
            after_ranks.append(after_rank)

        latencies.append(latency)

        print(f"\nQuestion {index}: {query}")
        print("Rank before reranking:", before_rank)
        print("Rank after reranking:", after_rank)
        print(f"Extra latency: {latency:.2f} ms")

    print("\n" + "=" * 60)
    print("FINAL RESULTS")

    if before_ranks:
        print(
            "Average rank before:",
            round(sum(before_ranks) / len(before_ranks), 2)
        )

    if after_ranks:
        print(
            "Average rank after:",
            round(sum(after_ranks) / len(after_ranks), 2)
        )

    print(
        "Average reranking latency:",
        round(sum(latencies) / len(latencies), 2),
        "ms"
    )


if __name__ == "__main__":
    evaluate()
