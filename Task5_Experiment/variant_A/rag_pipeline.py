
import json
import time
import requests
from pathlib import Path

from pypdf import PdfReader



BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = Path(__file__).resolve().parent

CHUNK_SIZE = 256
CHUNK_OVERLAP = 50

EMBEDDING_MODEL = "nomic-ai/nomic-embed-text-v1"
OLLAMA_EMBED_MODEL = "nomic-embed-text:latest"
GENERATION_MODEL = "llama3.2:3b"

OLLAMA_URL = "http://localhost:11434/api"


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
            end = start + CHUNK_SIZE
            chunk_text = text[start:end].strip()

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
            "model": OLLAMA_EMBED_MODEL,
            "input": texts
        },
        timeout=180
    )
    response.raise_for_status()
    return response.json()["embeddings"]


def generate_answer(question, contexts):
    context_text = "\n\n".join(contexts)

    prompt = f"""
Answer the question using only the context below.
If the answer is not available in the context, say:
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


def build_index():
    documents = load_documents()
    chunks = create_chunks(documents)

    if not chunks:
        raise ValueError("No PDF text found. Check the data folder.")

    embeddings = get_embeddings([chunk["text"] for chunk in chunks])

    index = {
        "chunks": chunks,
        "embeddings": embeddings
    }

    index_path = OUTPUT_DIR / "vector_index.json"

    with open(index_path, "w", encoding="utf-8") as file:
        json.dump(index, file, ensure_ascii=False)

    print(f"Documents loaded: {len(documents)}")
    print(f"Chunks created: {len(chunks)}")

    return index



def vector_search(question, index, k=5):
    import numpy as np

    query_embedding = np.array(
        get_embeddings([question])[0]
    )

    embeddings = np.array(index["embeddings"])

    scores = np.dot(embeddings, query_embedding) / (
        np.linalg.norm(embeddings, axis=1)
        * np.linalg.norm(query_embedding)
        + 1e-10
    )

    top_indices = scores.argsort()[::-1][:k]

    return [
        index["chunks"][int(i)]["text"]
        for i in top_indices
    ]



def run_question(question, index):
    start_time = time.perf_counter()

    contexts = vector_search(question, index, k=5)
    answer = generate_answer(question, contexts)

    elapsed = time.perf_counter() - start_time

    return {
        "question": question,
        "answer": answer,
        "contexts": contexts,
        "time_seconds": round(elapsed, 3)
    }


def main():
    index = build_index()

    questions_path = DATA_DIR / "golden_questions.json"

    with open(questions_path, "r", encoding="utf-8") as file:
        questions = json.load(file)

    results = []

    for number, item in enumerate(questions, start=1):
        result = run_question(item["question"], index)

        result["id"] = item["id"]
        result["ground_truth"] = item["ground_truth"]

        results.append(result)

        print(f"\nQuestion {number}/30")
        print("Q:", result["question"])
        print("A:", result["answer"])
        print("Time:", result["time_seconds"], "seconds")

    results_path = OUTPUT_DIR / "results.json"

    with open(results_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nVariant A completed.")
    print("Results saved:", results_path)


if __name__ == "__main__":
    main()
