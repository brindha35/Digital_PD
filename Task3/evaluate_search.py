
from bm25_search import bm25_search
from vector_search import vector_search
from hybrid_search import hybrid_search

# 10 test questions
test_questions = [
    "What is the status of leave ID L204?",
    "Find leave record L180 for Nisha",
    "What is employee ID 304's leave type?",
    "What is Rahul's leave record L205 status?",
    "Which leave did Suresh request under L177?",
    "How can employees request time off?",
    "What information should a leave request contain?",
    "How are leave requests approved?",
    "What should employees do when they need time away from work?",
    "How can teams maintain work coverage when employees take leave?"
]

for number, question in enumerate(test_questions, 1):
    print("\n" + "=" * 70)
    print(f"QUESTION {number}: {question}")

    print("\n--- BM25 TOP 3 ---")
    bm25_results = bm25_search(question, k=3)

    for i, result in enumerate(bm25_results, 1):
        print(f"\nResult {i}")
        print("Source:", result["metadata"].get("source"))
        print("Text:", result["text"][:250].replace("\n", " "))

    print("\n--- VECTOR TOP 3 ---")
    vector_results = vector_search(question, k=3)

    for i, result in enumerate(vector_results, 1):
        print(f"\nResult {i}")
        print("Source:", result["metadata"].get("source"))
        print("Text:", result["text"][:250].replace("\n", " "))

    print("\n--- HYBRID TOP 3 ---")
    hybrid_results = hybrid_search(question, k=3, weight=0.5)

    for i, result in enumerate(hybrid_results, 1):
        print(f"\nResult {i}")
        print("Source:", result["metadata"].get("source"))
        print("RRF Score:", result["rrf_score"])
        print("Text:", result["text"][:250].replace("\n", " "))
