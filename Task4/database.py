
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "company.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Employees table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL
        )
    """)

    # Leaves table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leaves (
            leave_id INTEGER PRIMARY KEY,
            emp_id INTEGER,
            total_leaves INTEGER,
            used_leaves INTEGER,
            FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
        )
    """)

    # Payslips table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payslips (
            payslip_id INTEGER PRIMARY KEY,
            emp_id INTEGER,
            month TEXT,
            salary REAL,
            FOREIGN KEY (emp_id) REFERENCES employees(emp_id)
        )
    """)

    # Sample employee data
    cursor.executemany("""
        INSERT OR IGNORE INTO employees
        (emp_id, name, department)
        VALUES (?, ?, ?)
    """, [
        (101, "Arun", "IT"),
        (102, "Priya", "HR"),
        (103, "Ravi", "Finance"),
        (104, "Divya", "IT"),
        (105, "Karthik", "Sales")
    ])

    # Sample leave data
    cursor.executemany("""
        INSERT OR IGNORE INTO leaves
        (leave_id, emp_id, total_leaves, used_leaves)
        VALUES (?, ?, ?, ?)
    """, [
        (1, 101, 20, 5),
        (2, 102, 20, 8),
        (3, 103, 20, 4),
        (4, 104, 20, 10),
        (5, 105, 20, 6)
    ])

    # Sample payslip data
    cursor.executemany("""
        INSERT OR IGNORE INTO payslips
        (payslip_id, emp_id, month, salary)
        VALUES (?, ?, ?, ?)
    """, [
        (1, 101, "November", 45000),
        (2, 102, "November", 40000),
        (3, 103, "November", 50000),
        (4, 104, "November", 42000),
        (5, 105, "November", 38000)
    ])

    conn.commit()
    conn.close()

    print("Database and tables created successfully!")


if __name__ == "__main__":
    create_tables()
