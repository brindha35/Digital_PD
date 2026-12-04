
import hashlib
import json
import os

REGISTRY_PATH = "output/index_registry.json"


def file_hash(file_path):
    """Generate SHA-256 hash for a file."""

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for data in iter(lambda: file.read(4096), b""):
            sha256.update(data)

    return sha256.hexdigest()


def load_registry():
    """Load previously indexed file hashes."""

    if not os.path.exists(REGISTRY_PATH):
        return {}

    with open(REGISTRY_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def needs_reindex(file_path, registry):
    """Check whether a file is new or has changed."""

    current_hash = file_hash(file_path)
    previous_hash = registry.get(file_path)

    return current_hash != previous_hash


def update_registry(file_path, registry):
    """Save the latest file hash after successful ingestion."""

    registry[file_path] = file_hash(file_path)


def save_registry(registry):
    """Save all file hashes into JSON."""

    os.makedirs("output", exist_ok=True)

    with open(REGISTRY_PATH, "w", encoding="utf-8") as file:
        json.dump(registry, file, indent=4)
