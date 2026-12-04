
import sqlite3
from database import DB_PATH


def get_leave_balance(emp_id: int):
    """Get remaining leave balance for an employee."""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT total_leaves, used_leaves
        FROM leaves
        WHERE emp_id = ?
        """,
        (emp_id,)
    )

    result = cursor.fetchone()
    conn.close()

    if result is None:
        return {"error": "Employee not found"}

    total, used = result

    return {
        "emp_id": emp_id,
        "total_leaves": total,
        "used_leaves": used,
        "remaining_leaves": total - used
    }


def get_payslip(emp_id: int, month: str):
    """Get salary details for an employee and month."""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT salary
        FROM payslips
        WHERE emp_id = ? AND LOWER(month) = LOWER(?)
        """,
        (emp_id, month)
    )

    result = cursor.fetchone()
    conn.close()

    if result is None:
        return {"error": "Payslip not found"}

    return {
        "emp_id": emp_id,
        "month": month,
        "salary": result[0]
    }


def count_employees(department: str):
    """Count employees in a department."""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM employees
        WHERE LOWER(department) = LOWER(?)
        """,
        (department,)
    )

    result = cursor.fetchone()
    conn.close()

    return {
        "department": department,
        "employee_count": result[0]
    }
