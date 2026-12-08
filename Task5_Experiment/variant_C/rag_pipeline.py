
import json
import sys
import time
import numpy as np

from pathlib import Path
from sentence_transformers import CrossEncoder

BASE_DIR = Path(__file__).resolve().parents[1]
VARIANT_B_DIR = BASE_DIR / "variant_B"
OUTPUT_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(VARIANT_B_DIR))

from rag_pipeline import (
    load_documents,
    create_chunks,
    get_embeddings,
    hybrid_search,
    generate_answer
)

RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def rerank_documents(question, contexts, reranker, top_k=5):
    pairs = [
        [question, context]
        for context in contexts
    ]

    scores = reranker.predict(pairs)

    ranked_indices = np.argsort(scores)[::-1][:top_k]

    return [
        contexts[int(index)]
        for index in ranked_indices
    ]


def main():
    print("Loading documents...")

    documents = load_documents()
    chunks = create_chunks(documents)

    if not chunks:
        raise ValueError("No PDF text found.")

    print("Documents loaded:", len(documents))
    print("Chunks created:", len(chunks))

    print("\nCreating embeddings...")

    embeddings = get_embeddings(
        [chunk["text"] for chunk in chunks]
    )

    print("\nLoading Cross-Encoder model...")

    reranker = CrossEncoder(RERANKER_MODEL)

    questions_path = BASE_DIR / "data" / "golden_questions.json"

    with open(questions_path, "r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    for number, item in enumerate(questions, start=1):
        start_time = time.perf_counter()

        # Step 1: Retrieve top 20 using hybrid search
        retrieved_contexts = hybrid_search(
            item["question"],
            chunks,
            embeddings,
            k=20
        )

        # Step 2: Rerank and keep top 5
        final_contexts = rerank_documents(
            item["question"],
            retrieved_contexts,
            reranker,
            top_k=5
        )

        # Step 3: Generate answer using Ollama
        answer = generate_answer(
            item["question"],
            final_contexts
        )

        elapsed = time.perf_counter() - start_time

        results.append({
            "id": item["id"],
            "question": item["question"],
            "ground_truth": item["ground_truth"],
            "answer": answer,
            "contexts": final_contexts,
            "time_seconds": round(elapsed, 3)
        })

        print(f"\nQuestion {number}/30")
        print("Q:", item["question"])
        print("A:", answer)
        print("Time:", round(elapsed, 3), "seconds")

    results_path = OUTPUT_DIR / "results.json"

    with open(results_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nVariant C completed.")
    print("Results saved:", results_path)


if __name__ == "__main__":
    main()
