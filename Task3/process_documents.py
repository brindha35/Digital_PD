
from ingestion import ingest_documents


def main():
    print("Starting Enterprise RAG Ingestion...")
    print("--------------------------------------")

    ingest_documents()

    print("\nIngestion process completed!")


if __name__ == "__main__":
    main()
