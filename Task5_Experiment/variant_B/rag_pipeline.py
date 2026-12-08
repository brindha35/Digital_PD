
import json
import re
import time
import requests
import numpy as np

from pathlib import Path
from pypdf import PdfReader


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = Path(__file__).resolve().parent

CHUNK_SIZE = 512
CHUNK_OVERLAP = 50

EMBED_MODEL = "nomic-embed-text:latest"
GENERATION_MODEL = "llama3.2:3b"

OLLAMA_URL = "http://localhost:11434/api"
RRF_K = 60
ALPHA = 0.5


def load_documents():
    documents = []

    for pdf_path in DATA_DIR.glob("*.pdf"):
        reader = PdfReader(str(pdf_path))

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                documents.append({
                    "text": text,
                    "source": pdf_path.name,
                    "page": page_number
                })

    return documents


def create_chunks(documents):
    chunks = []

    for document in documents:
        text = document["text"]
        start = 0

        while start < len(text):
            chunk_text = text[start:start + CHUNK_SIZE].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "source": document["source"],
                    "page": document["page"]
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def get_embeddings(texts):
    response = requests.post(
        f"{OLLAMA_URL}/embed",
        json={
            "model": EMBED_MODEL,
            "input": texts
        },
        timeout=180
    )

    response.raise_for_status()
    return response.json()["embeddings"]


def tokenize(text):
    return re.findall(r"[a-zA-Z0-9-]+", text.lower())


def bm25_search(query, chunks, k=20):
    documents = [tokenize(chunk["text"]) for chunk in chunks]
    query_tokens = tokenize(query)

    total_docs = len(documents)
    avg_length = sum(len(doc) for doc in documents) / max(total_docs, 1)

    scores = []

    for tokens in documents:
        score = 0.0
        doc_length = len(tokens)

        for term in query_tokens:
            frequency = tokens.count(term)

            if frequency == 0:
                continue

            document_frequency = sum(
                1 for doc in documents if term in doc
            )

            idf = np.log(
                1 + (total_docs - document_frequency + 0.5)
                / (document_frequency + 0.5)
            )

            numerator = frequency * 2.2
            denominator = frequency + 1.2 * (
                0.25 + 0.75 * doc_length / max(avg_length, 1)
            )

            score += idf * numerator / denominator

        scores.append(score)

    ranked = np.argsort(scores)[::-1][:k]

    return [int(i) for i in ranked]


def vector_search(query, chunks, embeddings, k=20):
    query_embedding = np.array(get_embeddings([query])[0])
    vectors = np.array(embeddings)

    scores = np.dot(vectors, query_embedding) / (
        np.linalg.norm(vectors, axis=1)
        * np.linalg.norm(query_embedding)
        + 1e-10
    )

    return [
        int(i) for i in scores.argsort()[::-1][:k]
    ]


def hybrid_search(query, chunks, embeddings, k=5):
    bm25_results = bm25_search(query, chunks, k=20)
    vector_results = vector_search(query, chunks, embeddings, k=20)

    combined_scores = {}

    for rank, index in enumerate(bm25_results, start=1):
        combined_scores[index] = (
            combined_scores.get(index, 0)
            + ALPHA / (RRF_K + rank)
        )

    for rank, index in enumerate(vector_results, start=1):
        combined_scores[index] = (
            combined_scores.get(index, 0)
            + (1 - ALPHA) / (RRF_K + rank)
        )

    ranked_indices = sorted(
        combined_scores,
        key=combined_scores.get,
        reverse=True
    )

    return [
        chunks[index]["text"]
        for index in ranked_indices[:k]
    ]


def generate_answer(question, contexts):
    context_text = "\n\n".join(contexts)

    prompt = f"""
Answer using only the provided context.
If the answer is unavailable, say:
"I could not find this information in the provided documents."

Context:
{context_text}

Question: {question}

Answer:
"""

    response = requests.post(
        f"{OLLAMA_URL}/generate",
        json={
            "model": GENERATION_MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )

    response.raise_for_status()
    return response.json()["response"].strip()


def main():
    documents = load_documents()
    chunks = create_chunks(documents)

    if not chunks:
        raise ValueError("No PDF text found.")

    embeddings = get_embeddings(
        [chunk["text"] for chunk in chunks]
    )

    print("Documents loaded:", len(documents))
    print("Chunks created:", len(chunks))

    with open(
        DATA_DIR / "golden_questions.json",
        "r",
        encoding="utf-8"
    ) as file:
        questions = json.load(file)

    results = []

    for number, item in enumerate(questions, start=1):
        start_time = time.perf_counter()

        contexts = hybrid_search(
            item["question"],
            chunks,
            embeddings,
            k=5
        )

        answer = generate_answer(item["question"], contexts)

        elapsed = time.perf_counter() - start_time

        results.append({
            "id": item["id"],
            "question": item["question"],
            "ground_truth": item["ground_truth"],
            "answer": answer,
            "contexts": contexts,
            "time_seconds": round(elapsed, 3)
        })

        print(f"\nQuestion {number}/30")
        print("Q:", item["question"])
        print("A:", answer)
        print("Time:", round(elapsed, 3), "seconds")

    results_path = OUTPUT_DIR / "results.json"

    with open(results_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nVariant B completed.")
    print("Results saved:", results_path)


if __name__ == "__main__":
    main()
