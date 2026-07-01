from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BASE_DIR / "sample_data"
OUTPUT_DIR = BASE_DIR / "output"


def generate_excel_file() -> None:
    rows = [
        {
            "Employee ID": "101",
            "Employee Name": "Rohan Jain",
            "Department": "IT",
            "Salary": 75000,
            "Joining Date": "2024-01-10",
        },
        {
            "Employee ID": "102",
            "Employee Name": "Aisha Khan",
            "Department": "Finance",
            "Salary": 68000,
            "Joining Date": "2023-11-05",
        },
        {
            "Employee ID": "103",
            "Employee Name": "Neeraj Mehta",
            "Department": "HR",
            "Salary": 62000,
            "Joining Date": "2022-09-14",
        },
    ]
    pd.DataFrame(rows).to_excel(SAMPLE_DIR / "employees.xlsx", index=False)


def generate_csv_file() -> None:
    rows = [
        {
            "emp_id": "104",
            "name": "Kavya Rao",
            "dept": "Analytics",
            "monthly_salary": 72000,
            "join_date": "2024-03-01",
        },
        {
            "emp_id": "105",
            "name": "Omar Ali",
            "dept": "IT",
            "monthly_salary": 70000,
            "join_date": "2023-07-18",
        },
        {
            "emp_id": "103",
            "name": "Neeraj Mehta",
            "dept": "HR",
            "monthly_salary": 62000,
            "join_date": "2022-09-14",
        },
    ]
    pd.DataFrame(rows).to_csv(SAMPLE_DIR / "employees.csv", index=False)


def generate_json_file() -> None:
    rows = [
        {
            "id": "109",
            "employee": "Tara Sen",
            "team": "Product",
            "compensation": 88000,
            "started_on": "2023-04-12",
        },
        {
            "id": "110",
            "employee": "Vikas Roy",
            "team": "Support",
            "compensation": "not-a-number",
            "started_on": "2024-05-05",
        },
    ]
    pd.DataFrame(rows).to_json(
        SAMPLE_DIR / "employees.json",
        orient="records",
        indent=2,
    )


def generate_sqlite_database() -> None:
    rows = [
        ("106", "Mira Shah", "Finance", 83000, "2021-06-21"),
        ("107", "Dev Patel", "Operations", 59000, "2024-02-11"),
        ("108", "Leena Das", "IT", 91000, "2020-12-09"),
    ]

    database_path = SAMPLE_DIR / "employees.db"
    with sqlite3.connect(database_path) as connection:
        connection.execute("DROP TABLE IF EXISTS employees")
        connection.execute(
            """
            CREATE TABLE employees (
                employee_code TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                business_unit TEXT NOT NULL,
                salary_amount REAL NOT NULL,
                date_of_joining TEXT NOT NULL
            )
            """
        )
        connection.executemany(
            """
            INSERT INTO employees (
                employee_code,
                full_name,
                business_unit,
                salary_amount,
                date_of_joining
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            rows,
        )


def main() -> None:
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    generate_excel_file()
    generate_csv_file()
    generate_json_file()
    generate_sqlite_database()

    print("Sample data generated:")
    print(f"- {SAMPLE_DIR / 'employees.xlsx'}")
    print(f"- {SAMPLE_DIR / 'employees.csv'}")
    print(f"- {SAMPLE_DIR / 'employees.json'}")
    print(f"- {SAMPLE_DIR / 'employees.db'}")


if __name__ == "__main__":
    main()
