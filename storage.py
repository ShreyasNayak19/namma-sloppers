"""
storage.py - Reading and writing BudgetBuddy data files.

Uses only Python's built-in csv, json, and os modules:
- Income records  -> data/income.csv
- Expense records -> data/expenses.json
- Users           -> data/users.json
- Monthly budgets -> data/budgets.json
- Text report     -> reports/budget_report.txt
"""

import csv
import json
import os


# Keep all data/report folders inside this project directory,
# even if the user runs `python main.py` from another working directory.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

INCOME_FILE = os.path.join(DATA_DIR, "income.csv")
EXPENSES_FILE = os.path.join(DATA_DIR, "expenses.json")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
BUDGETS_FILE = os.path.join(DATA_DIR, "budgets.json")
REPORT_FILE = os.path.join(REPORTS_DIR, "budget_report.txt")

INCOME_COLUMNS = ["income_id", "source", "date", "amount"]


def ensure_folders():
    """Create the data/ and reports/ folders if they do not exist yet."""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)


def load_income(file_path=None):
    """Load income records from CSV into a list of dictionaries."""
    path = file_path or INCOME_FILE
    if not os.path.exists(path):
        return []

    records = []
    try:
        with open(path, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                income_id = str(row.get("income_id", "")).strip()
                if not income_id:
                    continue
                try:
                    amount = float(row.get("amount", 0))
                except ValueError:
                    amount = 0.0
                records.append({
                    "income_id": income_id,
                    "source": str(row.get("source", "")).strip(),
                    "date": str(row.get("date", "")).strip(),
                    "amount": amount,
                })
    except OSError:
        return []
    return records


def save_income(income_list, file_path=None):
    """Save the list of income dictionaries to a CSV file."""
    path = file_path or INCOME_FILE
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=INCOME_COLUMNS)
        writer.writeheader()
        for item in income_list:
            writer.writerow({
                "income_id": item["income_id"],
                "source": item["source"],
                "date": item["date"],
                "amount": f"{float(item['amount']):.2f}",
            })
    return path


def load_expenses(file_path=None):
    """Load expense records from JSON into a list of dictionaries."""
    path = file_path or EXPENSES_FILE
    if not os.path.exists(path):
        return []

    try:
        with open(path, mode="r", encoding="utf-8") as file:
            raw_data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(raw_data, list):
        return []

    records = []
    for row in raw_data:
        if not isinstance(row, dict):
            continue
        expense_id = str(row.get("expense_id", "")).strip()
        if not expense_id:
            continue
        try:
            amount = float(row.get("amount", 0))
        except ValueError:
            amount = 0.0
        records.append({
            "expense_id": expense_id,
            "category": str(row.get("category", "")).strip(),
            "description": str(row.get("description", "")).strip(),
            "date": str(row.get("date", "")).strip(),
            "amount": amount,
        })
    return records


def save_expenses(expense_list, file_path=None):
    """Save the list of expense dictionaries to a JSON file."""
    path = file_path or EXPENSES_FILE
    os.makedirs(os.path.dirname(path), exist_ok=True)

    clean_list = []
    for item in expense_list:
        clean_list.append({
            "expense_id": item["expense_id"],
            "category": item["category"],
            "description": item["description"],
            "date": item["date"],
            "amount": round(float(item["amount"]), 2),
        })

    with open(path, mode="w", encoding="utf-8") as file:
        json.dump(clean_list, file, indent=4)
    return path


def load_users(file_path=None):
    """Load registered users and the active user ID from JSON."""
    path = file_path or USERS_FILE
    empty_state = {"active_user_id": "", "users": []}
    if not os.path.exists(path):
        return empty_state

    try:
        with open(path, mode="r", encoding="utf-8") as file:
            raw_data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return empty_state

    if not isinstance(raw_data, dict):
        return empty_state

    users = []
    for item in raw_data.get("users", []):
        if not isinstance(item, dict):
            continue
        user_id = str(item.get("user_id", "")).strip()
        if not user_id:
            continue
        users.append({
            "user_id": user_id,
            "name": str(item.get("name", "")).strip(),
            "contact": str(item.get("contact", "")).strip(),
        })

    active_id = str(raw_data.get("active_user_id", "")).strip()
    valid_ids = [u["user_id"] for u in users]
    if active_id not in valid_ids:
        active_id = users[0]["user_id"] if users else ""

    return {"active_user_id": active_id, "users": users}


def save_users(users_list, active_user_id, file_path=None):
    """Save registered users and active user ID to JSON."""
    path = file_path or USERS_FILE
    os.makedirs(os.path.dirname(path), exist_ok=True)

    payload = {
        "active_user_id": active_user_id,
        "users": users_list,
    }
    with open(path, mode="w", encoding="utf-8") as file:
        json.dump(payload, file, indent=4)
    return path


def load_budgets(file_path=None):
    """Load monthly budget limits (YYYY-MM -> float limit) from JSON."""
    path = file_path or BUDGETS_FILE
    if not os.path.exists(path):
        return {}

    try:
        with open(path, mode="r", encoding="utf-8") as file:
            raw_data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}

    if not isinstance(raw_data, dict):
        return {}

    budgets = {}
    for month_key, limit_val in raw_data.items():
        try:
            amount = float(limit_val)
            if amount > 0:
                budgets[str(month_key).strip()] = amount
        except (TypeError, ValueError):
            continue
    return budgets


def save_budgets(budgets_dict, file_path=None):
    """Save monthly budget limits dictionary to JSON."""
    path = file_path or BUDGETS_FILE
    os.makedirs(os.path.dirname(path), exist_ok=True)

    clean_budgets = {}
    for month_key in sorted(budgets_dict.keys()):
        clean_budgets[month_key] = round(float(budgets_dict[month_key]), 2)

    with open(path, mode="w", encoding="utf-8") as file:
        json.dump(clean_budgets, file, indent=4)
    return path


def load_all_data():
    """Load users, income, expenses, and budgets in one dictionary."""
    ensure_folders()
    users_state = load_users()
    return {
        "users": users_state["users"],
        "active_user_id": users_state["active_user_id"],
        "income": load_income(),
        "expenses": load_expenses(),
        "budgets": load_budgets(),
    }


def save_all_data(data):
    """Save users, income, expenses, and budgets to disk."""
    ensure_folders()
    save_users(data["users"], data["active_user_id"])
    save_income(data["income"])
    save_expenses(data["expenses"])
    save_budgets(data["budgets"])


def save_text_report(report_text, file_path=None):
    """Write a formatted plain-text budget report to reports/budget_report.txt."""
    path = file_path or REPORT_FILE
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with open(path, mode="w", encoding="utf-8") as file:
        file.write(report_text)
    return path


def build_sample_data():
    """Return realistic sample data for fast hackathon demos."""
    return {
        "active_user_id": "U001",
        "users": [
            {"user_id": "U001", "name": "Aarav Sharma", "contact": "9876543210"},
            {"user_id": "U002", "name": "Diya Nair", "contact": "9123456780"},
        ],
        "income": [
            {"income_id": "INC001", "source": "Salary", "date": "2026-12-01", "amount": 28000.0},
            {"income_id": "INC002", "source": "Freelance", "date": "2026-12-08", "amount": 6500.0},
            {"income_id": "INC003", "source": "Scholarship", "date": "2026-12-15", "amount": 5000.0},
            {"income_id": "INC004", "source": "Dividends", "date": "2026-12-20", "amount": 1500.0},
            {"income_id": "INC005", "source": "Salary", "date": "2026-11-01", "amount": 28000.0},
            {"income_id": "INC006", "source": "Tutoring", "date": "2026-11-18", "amount": 4200.0},
        ],
        "expenses": [
            {"expense_id": "EXP001", "category": "Rent", "description": "Hostel / PG Monthly Rent", "date": "2026-12-02", "amount": 9500.0},
            {"expense_id": "EXP002", "category": "Food", "description": "Groceries and canteen meals", "date": "2026-12-05", "amount": 4200.0},
            {"expense_id": "EXP003", "category": "Transport", "description": "Metro pass and cab rides", "date": "2026-12-07", "amount": 1850.0},
            {"expense_id": "EXP004", "category": "Education", "description": "Python books and hackathon kit", "date": "2026-12-10", "amount": 3200.0},
            {"expense_id": "EXP005", "category": "Shopping", "description": "Winter jacket and sneakers", "date": "2026-12-14", "amount": 4800.0},
            {"expense_id": "EXP006", "category": "Entertainment", "description": "Movie night with friends", "date": "2026-12-19", "amount": 1450.0},
            {"expense_id": "EXP007", "category": "Food", "description": "Team dinner celebration", "date": "2026-12-21", "amount": 2600.0},
            {"expense_id": "EXP008", "category": "Rent", "description": "Hostel / PG Monthly Rent", "date": "2026-11-02", "amount": 9500.0},
            {"expense_id": "EXP009", "category": "Food", "description": "Monthly groceries and mess", "date": "2026-11-12", "amount": 3900.0},
            {"expense_id": "EXP010", "category": "Utilities", "description": "Mobile and Wi-Fi recharge", "date": "2026-11-20", "amount": 1100.0},
        ],
        "budgets": {
            "2026-12": 24000.0,  # Intentionally exceeded (27,600 spent) to demo alerts
            "2026-11": 20000.0,  # Within budget (14,500 spent)
        },
    }
