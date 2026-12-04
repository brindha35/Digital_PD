
import os
import json
import time

from chunking import split_text
from hashing import (
    load_registry,
    needs_reindex,
    update_registry,
    save_registry
)
from pdf_loader import load_pdf
from csv_loader import load_csv


POLICY_FOLDER = "data/policies"
EXPORT_FOLDER = "data/exports"
OUTPUT_FILE = "output/chunks.json"


def ingest_documents():

    start_time = time.time()

    registry = load_registry()

    # Load previously generated chunks
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
            all_chunks = json.load(file)
    else:
        all_chunks = []

    updated_chunks = []
    current_files = set()

    summary = {
        "PDF": {"files": 0, "chunks": 0},
        "CSV": {"files": 0, "chunks": 0}
    }

    skipped = 0

    os.makedirs("output", exist_ok=True)

    sources = [
        (POLICY_FOLDER, "PDF"),
        (EXPORT_FOLDER, "CSV")
    ]

    for folder, source_type in sources:

        if not os.path.exists(folder):
            continue

        for filename in sorted(os.listdir(folder)):

            file_path = os.path.join(folder, filename)

            if not os.path.isfile(file_path):
                continue

            if source_type == "PDF" and not filename.lower().endswith(".pdf"):
                continue

            if source_type == "CSV" and not filename.lower().endswith(".csv"):
                continue

            current_files.add(file_path)

            # Keep existing chunks for unchanged files
            if not needs_reindex(file_path, registry):

                existing = [
                    chunk for chunk in all_chunks
                    if chunk["metadata"]["file_path"] == file_path
                ]

                updated_chunks.extend(existing)

                summary[source_type]["files"] += 1
                summary[source_type]["chunks"] += len(existing)

                print(f"Skipped unchanged: {filename}")
                skipped += 1
                continue

            print(f"Processing: {filename}")

            if source_type == "PDF":
                documents = load_pdf(file_path)
            else:
                documents = load_csv(file_path)

            file_chunks = []

            for document in documents:

                text = document["text"]
                metadata = document["metadata"]

                if source_type == "PDF":
                    text_chunks = split_text(text)
                else:
                    text_chunks = [text]

                for chunk in text_chunks:

                    file_chunks.append({
                        "text": chunk,
                        "metadata": metadata
                    })

            updated_chunks.extend(file_chunks)

            summary[source_type]["files"] += 1
            summary[source_type]["chunks"] += len(file_chunks)

            update_registry(file_path, registry)

    # Remove registry entries for deleted source files
    registry = {
        path: file_hash
        for path, file_hash in registry.items()
        if path in current_files
    }

    save_registry(registry)

    # Save the complete index, including unchanged chunks
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(updated_chunks, file, indent=4, ensure_ascii=False)

    elapsed_time = time.time() - start_time

    print("\n========== INGESTION SUMMARY ==========")

    print(
        f"PDF: {summary['PDF']['files']} files, "
        f"{summary['PDF']['chunks']} chunks"
    )

    print(
        f"CSV: {summary['CSV']['files']} files, "
        f"{summary['CSV']['chunks']} chunks"
    )

    print(f"Skipped (unchanged): {skipped}")
    print(f"Total chunks: {len(updated_chunks)}")
    print(f"Time: {elapsed_time:.2f} seconds")

    print("=======================================")


if __name__ == "__main__":
    from hashing import file_hash
    ingest_documents()
