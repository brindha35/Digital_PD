
import os
import json

from hashing import file_hash, needs_reindex
from metadata import extract_file_metadata
from chunking import create_chunks
from datetime import datetime


DATA_FOLDER = "data"
REGISTRY_PATH = "output/index_registry.json"
CHUNKS_PATH = "output/chunks.json"


def process_document(path):

    file_name = os.path.basename(path)

    # Check whether indexing is required
    if not needs_reindex(path):
        print(f"SKIPPED: {file_name} (No changes)")
        return

    print(f"PROCESSING: {file_name}")

    # Create chunks
    new_chunks = create_chunks(path)

    # Load existing chunks
    if os.path.exists(CHUNKS_PATH):
        with open(CHUNKS_PATH, "r") as file:
            all_chunks = json.load(file)
    else:
        all_chunks = []

    # Remove old chunks belonging to this file
    all_chunks = [
        chunk for chunk in all_chunks
        if chunk["metadata"]["source"] != file_name
    ]

    # Add updated chunks
    all_chunks.extend(new_chunks)

    with open(CHUNKS_PATH, "w") as file:
        json.dump(all_chunks, file, indent=4)

    # Update registry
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

    print(f"INDEXED: {file_name} | {len(new_chunks)} chunks")


def process_all_documents():

    for file_name in os.listdir(DATA_FOLDER):

        path = os.path.join(DATA_FOLDER, file_name)

        if os.path.isfile(path):
            process_document(path)


if __name__ == "__main__":
    process_all_documents()
