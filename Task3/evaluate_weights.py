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

print("\nWEIGHT TESTING RESULTS")
print("=" * 50)

best_weight = 0
best_hits = -1

for weight_step in range(0, 11):
    weight = weight_step / 10
    hits = 0

    for question, keywords in zip(test_questions, expected_keywords):
        results = hybrid_search(
            question,
            k=3,
            weight=weight
        )

        if check_hit(results, keywords):
            hits += 1

    hit_rate = hits * 10

    print(f"Weight: {weight:.1f} | Hits: {hits}/10 | Hit Rate: {hit_rate}%")

    if hits > best_hits:
        best_hits = hits
        best_weight = weight

print("\n" + "=" * 50)
print(f"BEST WEIGHT: {best_weight:.1f}")
print(f"BEST HIT RATE: {best_hits}/10 = {best_hits * 10}%")