
import re
import time

from router import route_question
from tools import (
    get_leave_balance,
    get_payslip,
    count_employees
)
from rag.rag_engine import get_policy_context


def extract_employee_id(question):
    match = re.search(r"\b(?:employee\s*)?(\d{3,})\b", question, re.IGNORECASE)

    if match:
        return int(match.group(1))

    return None


def execute_sql(question):
    """Choose and execute the correct safe SQL function."""

    question_lower = question.lower()
    emp_id = extract_employee_id(question)

    if any(word in question_lower for word in ["payslip", "salary"]):

        if emp_id is None:
            return {"error": "Please provide an employee ID."}

        month = "November"
        return get_payslip(emp_id, month)

    elif any(word in question_lower for word in [
        "leave balance", "remaining leaves", "used leaves"
    ]):

        if emp_id is None:
            return {"error": "Please provide an employee ID."}

        return get_leave_balance(emp_id)

    elif any(word in question_lower for word in [
        "employee count", "count employees", "how many employees"
    ]):

        departments = ["IT", "HR", "Finance", "Sales"]

        department = next(
            (d for d in departments if d.lower() in question_lower),
            None
        )

        if department is None:
            return {"error": "Please specify a department."}

        return count_employees(department)

    return {"error": "No matching SQL function found."}


def answer_question(question):
    """Route question and collect answers, sources and timings."""

    route = route_question(question)

    answer_parts = []
    sources = []
    timings = {}

    print("\n" + "=" * 60)
    print("QUESTION:", question)
    print("ROUTE CHOSEN:", route)

    # Policy question -> RAG
    if route in ["rag", "both"]:

        start = time.perf_counter()

        rag_result = get_policy_context(question)

        timings["RAG"] = round(
            time.perf_counter() - start, 4
        )

        if rag_result["context"]:
            answer_parts.append(
                "POLICY INFORMATION:\n" + rag_result["context"]
            )
            sources.extend(rag_result["sources"])
        else:
            answer_parts.append(
                "No relevant policy information found."
            )

    # Employee data question -> SQL
    if route in ["sql", "both"]:

        start = time.perf_counter()

        sql_result = execute_sql(question)

        timings["SQL"] = round(
            time.perf_counter() - start, 4
        )

        answer_parts.append(
            "EMPLOYEE DATA:\n" + str(sql_result)
        )

        sources.append({
            "source": "company.db",
            "type": "SQL database"
        })

    print("\nANSWER:")
    for part in answer_parts:
        print(part)

    print("\nSOURCES:")
    for source in sources:
        print(source)

    print("\nTIME TAKEN:")
    for route_name, duration in timings.items():
        print(f"{route_name}: {duration} seconds")

    print("=" * 60)

    return {
        "question": question,
        "route": route,
        "answer": answer_parts,
        "sources": sources,
        "timings": timings
    }


if __name__ == "__main__":

    question = input("Ask your question: ")

    answer_question(question)
