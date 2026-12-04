
import re


def route_question(question: str):
    """
    Route questions to RAG, SQL, or both.
    """

    question = question.lower()

    # Policy-related keywords
    policy_keywords = [
        "policy",
        "rules",
        "eligibility",
        "entitlement",
        "procedure",
        "guidelines",
        "how many leaves are allowed",
        "leave approval",
        "leave policy",
        "salary policy"
    ]

    # Specific employee data keywords
    data_keywords = [
        "leave balance",
        "remaining leaves",
        "used leaves",
        "payslip",
        "salary",
        "employee count",
        "count employees",
        "department",
        "emp_id",
        "employee id"
    ]

    has_policy = any(word in question for word in policy_keywords)

    has_data = (
        any(word in question for word in data_keywords)
        or bool(re.search(r"\b\d{3,}\b", question))
    )

    if has_policy and has_data:
        return "both"

    elif has_policy:
        return "rag"

    elif has_data:
        return "sql"

    else:
        return "rag"


if __name__ == "__main__":

    questions = [
        "What is the company leave policy?",
        "What is the leave balance of employee 101?",
        "Explain leave policy and check employee 101 leave balance."
    ]

    for question in questions:
        route = route_question(question)
        print(f"Question: {question}")
        print(f"Route: {route}")
        print("-" * 40)
