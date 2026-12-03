import json
import os
from datetime import datetime

from hashing import file_hash
from metadata import extract_file_metadata

REGISTRY_PATH = "output/index_registry.json"


def save_to_registry(path):

    file_name = os.path.basename(path)

    file_info = extract_file_metadata(path)

    registry = {}

    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH, "r") as file:
            registry = json.load(file)

    registry[file_name] = {
        "hash": file_hash(path),
        "file_name": file_name,
        "pages": file_info["pages"],
        "created_date": file_info["created_date"],
        "last_synced_at": datetime.now().isoformat()
    }

    with open(REGISTRY_PATH, "w") as file:
        json.dump(registry, file, indent=4)

    print(f"{file_name} saved to registry")