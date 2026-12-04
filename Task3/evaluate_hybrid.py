from bm25_search import bm25_search
from vector_search import vector_search
from hybrid_search import hybrid_search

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

# Expected keywords for checking whether the correct result appears in Top 3
expected_keywords = [
    ["L204"],
    ["L180"],
    ["304", "Annual"],
    ["L205"],
    ["L177"],
    ["leave", "request"],
    ["leave category", "start and end dates"],
    ["approval", "manager"],
    ["leave policy"],
    ["coverage plans"]
]

def check_hit(results, keywords):
    for result in results:
        text = result["text"].lower()
        if all(word.lower() in text for word in keywords):
            return True
    return False

bm25_hits = 0
vector_hits = 0
hybrid_hits = 0

for i, question in enumerate(test_questions):
    expected = expected_keywords[i]

    bm25_results = bm25_search(question, k=3)
    vector_results = vector_search(question, k=3)
    hybrid_results = hybrid_search(question, k=3, weight=0.5)

    bm25_hit = check_hit(bm25_results, expected)
    vector_hit = check_hit(vector_results, expected)
    hybrid_hit = check_hit(hybrid_results, expected)

    bm25_hits += bm25_hit
    vector_hits += vector_hit
    hybrid_hits += hybrid_hit

    print("\nQuestion:", question)
    print("BM25:", "HIT" if bm25_hit else "MISS")
    print("Vector:", "HIT" if vector_hit else "MISS")
    print("Hybrid:", "HIT" if hybrid_hit else "MISS")

print("\n" + "=" * 50)
print("FINAL HIT RATE COMPARISON")
print("=" * 50)

print(f"BM25:   {bm25_hits}/10 = {bm25_hits * 10}%")
print(f"Vector: {vector_hits}/10 = {vector_hits * 10}%")
print(f"Hybrid: {hybrid_hits}/10 = {hybrid_hits * 10}%")