
from main import answer_question

test_questions = [
    # 3 Policy questions - RAG
    {
        "question": "What is the company leave policy?",
        "expected_route": "rag"
    },
    {
        "question": "What are the different types of leave available?",
        "expected_route": "rag"
    },
    {
        "question": "Who is responsible for maintaining the leave schedule?",
        "expected_route": "rag"
    },

    # 3 Employee data questions - SQL
    {
        "question": "What is the leave balance of employee 101?",
        "expected_route": "sql"
    },
    {
        "question": "What is the November payslip salary of employee 102?",
        "expected_route": "sql"
    },
    {
        "question": "How many employees are there in IT department?",
        "expected_route": "sql"
    },

    # 2 Mixed questions - BOTH
    {
        "question": "Explain leave policy and check employee 101 leave balance.",
        "expected_route": "both"
    },
    {
        "question": "Explain payroll processing policy and check employee 102 salary.",
        "expected_route": "both"
    }
]


def run_evaluation():
    total = len(test_questions)
    route_correct = 0

    print("\n" + "=" * 70)
    print("TASK 4 - ROUTING EVALUATION")
    print("=" * 70)

    for index, test in enumerate(test_questions, start=1):
        question = test["question"]
        expected_route = test["expected_route"]

        result = answer_question(question)

        actual_route = result["route"]
        is_correct = actual_route == expected_route

        if is_correct:
            route_correct += 1

        print("\nEVALUATION RESULT:")
        print("Question:", question)
        print("Expected route:", expected_route)
        print("Actual route:", actual_route)
        print("Route correct:", "YES" if is_correct else "NO")

        print("-" * 70)

    print("\nFINAL ROUTING SUMMARY")
    print("Total questions:", total)
    print("Correct routes:", route_correct)
    print("Incorrect routes:", total - route_correct)
    print("Routing accuracy:", round(route_correct / total * 100, 2), "%")
    print("=" * 70)


if __name__ == "__main__":
    run_evaluation()
