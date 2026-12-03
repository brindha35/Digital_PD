
import os
import json
import requests
from datetime import datetime

from celery_app import celery_app
from chunking import create_chunks
from hashing import file_hash
from metadata import extract_file_metadata


CHUNKS_PATH = "output/chunks.json"
REGISTRY_PATH = "output/index_registry.json"

OLLAMA_URL = "http://172.19.160.1:11434/api/embeddings"
EMBEDDING_MODEL = "nomic-embed-text"


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3}
)
def ingest_document(self, path):

    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    os.makedirs("output", exist_ok=True)

    file_name = os.path.basename(path)

    print(f"PROCESSING: {file_name}")

    # Step 1: Extract document chunks
    new_chunks = create_chunks(path)

    if not new_chunks:
        raise ValueError("No text chunks found in document")

    # Step 2: Generate embeddings using Ollama
    for chunk in new_chunks:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": EMBEDDING_MODEL,
                "prompt": chunk["text"]
            },
            timeout=120
        )

        response.raise_for_status()

        chunk["embedding"] = response.json()["embedding"]

    # Step 3: Load existing chunks
    if os.path.exists(CHUNKS_PATH):
        with open(CHUNKS_PATH, "r") as file:
            all_chunks = json.load(file)
    else:
        all_chunks = []

    # Step 4: Replace old chunks for this file
    all_chunks = [
        chunk for chunk in all_chunks
        if chunk["metadata"]["source"] != file_name
    ]

    all_chunks.extend(new_chunks)

    # Step 5: Store chunks and embeddings
    with open(CHUNKS_PATH, "w") as file:
        json.dump(all_chunks, file, indent=4)

    # Step 6: Update registry
    file_info = extract_file_metadata(path)

    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "r") as file:
            registry = json.load(file)
    else:
        registry = {}

    registry[file_name] = {
        "hash": file_hash(path),
        "file_name": file_name,
        "pages": file_info["pages"],
        "created_date": file_info["created_date"],
        "last_synced_at": datetime.now().isoformat()
    }

    with open(REGISTRY_PATH, "w") as file:
        json.dump(registry, file, indent=4)

    print(f"SUCCESS: {file_name} | {len(new_chunks)} chunks")

    return {
        "status": "SUCCESS",
        "file_name": file_name,
        "chunks_created": len(new_chunks)
    }
