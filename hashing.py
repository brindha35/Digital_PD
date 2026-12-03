import hashlib
import json
import os

REGISTRY_PATH = "output/index_registry.json"


def file_hash(path):
    sha256 = hashlib.sha256()

    with open(path, "rb") as file:
        for data in iter(lambda: file.read(4096), b""):
            sha256.update(data)

    return sha256.hexdigest()


def needs_reindex(path):

    file_name = os.path.basename(path)
    new_hash = file_hash(path)

    with open(REGISTRY_PATH, "r") as file:
        registry = json.load(file)

    if file_name not in registry:
        return True

    old_hash = registry[file_name]["hash"]

    return old_hash != new_hash