
from sentence_transformers import CrossEncoder


# Load Cross-Encoder model
MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

print("Loading Cross-Encoder model...")

reranker_model = CrossEncoder(MODEL_NAME)

print("Cross-Encoder model loaded successfully!")


def get_document_text(document):
    """
    Extract text from a retrieved document.
    """

    if isinstance(document, str):
        return document

    for key in ["text", "content", "chunk_text", "page_content"]:
        if key in document:
            return str(document[key])

    raise ValueError("Document text field not found")


def rerank_documents(query, documents, top_k=5):
    """
    Rerank retrieved documents using Cross-Encoder.
    """

    if not documents:
        return []

    # Create query-document pairs
    pairs = [
        [query, get_document_text(doc)]
        for doc in documents
    ]

    # Calculate relevance scores
    scores = reranker_model.predict(pairs)

    # Attach scores to documents
    ranked_documents = []

    for document, score in zip(documents, scores):
        result = dict(document) if isinstance(document, dict) else {
            "text": document
        }

        result["reranker_score"] = float(score)

        ranked_documents.append(result)

    # Sort by relevance score
    ranked_documents.sort(
        key=lambda x: x["reranker_score"],
        reverse=True
    )

    # Return top 5
    return ranked_documents[:top_k]
