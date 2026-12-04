import matplotlib.pyplot as plt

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

weights = []
hit_rates = []

print("\nTesting weights...")

for step in range(11):
    weight = step / 10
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

    weights.append(weight)
    hit_rates.append(hit_rate)

    print(f"Weight: {weight:.1f} | Hit Rate: {hit_rate}%")

# Create graph
plt.figure(figsize=(9, 5))

plt.plot(weights, hit_rates, marker="o")

plt.xlabel("Vector Weight")
plt.ylabel("Hit Rate (%)")
plt.title("Hybrid Search: Weight vs Hit Rate")

plt.xticks(weights)
plt.yticks(range(0, 101, 10))
plt.ylim(0, 100)
plt.grid(True)

plt.savefig("weight_vs_hit_rate.png")
plt.show()

print("\nGraph saved as weight_vs_hit_rate.png")