# ============================================================================
#  BudgetBuddy - Personal Finance & Expense Tracking System
#  Built in 100% pure beginner-friendly Python (uses only csv, json, os)
#
#  Run this program with:
#      python budget_buddy.py
# ============================================================================

import csv
import json
import os


# ================= SETUP & FILE PATHS =================
# Save all data and report files directly inside the same folder as this
# Python script so they are easy to find and open during an invigilator demo.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

INCOME_FILE = os.path.join(BASE_DIR, "income.csv")
EXPENSES_FILE = os.path.join(BASE_DIR, "expenses.json")
USERS_FILE = os.path.join(BASE_DIR, "users.json")
BUDGETS_FILE = os.path.join(BASE_DIR, "budgets.json")
REPORT_FILE = os.path.join(BASE_DIR, "budget_report.txt")

# Column names used when reading and writing income.csv
INCOME_COLUMNS = ["income_id", "source", "date", "amount"]


# ================= HELPER & VALIDATION FUNCTIONS =================

# Print a neat title banner using '=' lines so every screen is easy to read.
def print_banner(title):
    print()
    print("=" * 72)
    print("  " + title)
    print("=" * 72)


# Print a thin '-' divider line between sections or table headers and rows.
def print_line():
    print("-" * 72)


# Check whether a year is a leap year (used to validate February 29 dates).
def is_leap_year(year):
    if year % 400 == 0:
        return True
    elif year % 100 == 0:
        return False
    elif year % 4 == 0:
        return True
    else:
        return False


# Check that a month string is in valid YYYY-MM format (for example, 2026-12).
def is_valid_month(month_text):
    text = month_text.strip()
    parts = text.split("-")
    if len(parts) != 2:
        return False

    year_str = parts[0]
    month_str = parts[1]
    if len(year_str) != 4 or len(month_str) != 2:
        return False
    if not year_str.isdigit() or not month_str.isdigit():
        return False

    year = int(year_str)
    month = int(month_str)
    if year < 1900 or year > 2100:
        return False
    if month < 1 or month > 12:
        return False

    return True


# Check that a date string is a real calendar date in YYYY-MM-DD format.
def is_valid_date(date_text):
    text = date_text.strip()
    parts = text.split("-")
    if len(parts) != 3:
        return False

    year_str = parts[0]
    month_str = parts[1]
    day_str = parts[2]
    if len(year_str) != 4 or len(month_str) != 2 or len(day_str) != 2:
        return False
    if not year_str.isdigit() or not month_str.isdigit() or not day_str.isdigit():
        return False

    year = int(year_str)
    month = int(month_str)
    day = int(day_str)
    if year < 1900 or year > 2100:
        return False
    if month < 1 or month > 12:
        return False

    # Decide the maximum valid day for the chosen month.
    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if is_leap_year(year):
        days_in_month[1] = 29

    max_day = days_in_month[month - 1]
    if day < 1 or day > max_day:
        return False

    return True


# Check that a contact number has between 7 and 15 digits (allows +, -, spaces).
def is_valid_contact(contact_text):
    text = contact_text.strip()
    if text == "":
        return False

    allowed = "0123456789+- ()"
    digit_count = 0
    for ch in text:
        if ch not in allowed:
            return False
        if ch.isdigit():
            digit_count = digit_count + 1

    if digit_count >= 7 and digit_count <= 15:
        return True
    else:
        return False


# Safely ask the user for a positive numeric amount using try/except ValueError.
def ask_positive_amount(prompt_text):
    while True:
        raw_text = input(prompt_text).strip().replace(",", "")
        try:
            amount = float(raw_text)
        except ValueError:
            print("  Invalid number! Please enter digits like 2500 or 1499.50.")
            continue

        if amount <= 0:
            print("  Amount must be greater than zero. Please try again.")
            continue

        return round(amount, 2)


# Safely convert text into a positive amount (returns None if invalid).
def parse_positive_amount(raw_text):
    cleaned = str(raw_text).strip().replace(",", "")
    try:
        amount = float(cleaned)
    except ValueError:
        return None
    if amount <= 0:
        return None
    return round(amount, 2)


# Ask the user for a valid date in YYYY-MM-DD format.
def ask_valid_date(prompt_text):
    while True:
        date_text = input(prompt_text).strip()
        if is_valid_date(date_text):
            return date_text
        print("  Invalid date! Please use YYYY-MM-DD format (e.g., 2026-12-23).")


# Ask the user for a valid month in YYYY-MM format.
def ask_valid_month(prompt_text):
    while True:
        month_text = input(prompt_text).strip()
        if is_valid_month(month_text):
            return month_text
        print("  Invalid month! Please use YYYY-MM format (e.g., 2026-12).")


# Shorten long text so aligned table columns never look messy or broken.
def shorten_text(text, max_length):
    value = str(text)
    if len(value) > max_length:
        return value[: max_length - 3] + "..."
    return value


# Helper function used by sort() to sort (name, amount) pairs by amount.
# Using a plain def function avoids lambda and keeps sorting beginner-friendly.
def get_pair_amount(pair):
    return pair[1]


# Wait for Enter so the user can read the output before the menu prints again.
def pause():
    input("\nPress Enter to continue...")


# Format an amount cleanly in Rupees.
def format_money(amount):
    return f"Rs. {amount:,.2f}"


# ================= SECTION D: REPORTS AND DATA MANAGEMENT =================
# (Defined early so Section A and Section B can auto-save after every change.)

# Save all income records to income.csv using Python's csv.DictWriter.
def save_income_csv(income_list):
    with open(INCOME_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=INCOME_COLUMNS)
        writer.writeheader()
        for record in income_list:
            row = {
                "income_id": record["income_id"],
                "source": record["source"],
                "date": record["date"],
                "amount": f"{record['amount']:.2f}",
            }
            writer.writerow(row)


# Load income records from income.csv using Python's csv.DictReader.
# If the file does not exist yet, return an empty list instead of crashing.
def load_income_csv():
    if not os.path.exists(INCOME_FILE):
        return []

    records = []
    try:
        with open(INCOME_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                income_id = row.get("income_id", "").strip()
                if income_id == "":
                    continue
                try:
                    amount = float(row.get("amount", 0))
                except ValueError:
                    amount = 0.0
                record = {
                    "income_id": income_id,
                    "source": row.get("source", "").strip(),
                    "date": row.get("date", "").strip(),
                    "amount": amount,
                }
                records.append(record)
    except OSError:
        return []

    return records


# Save all expense records to expenses.json using Python's json.dump.
def save_expenses_json(expense_list):
    with open(EXPENSES_FILE, mode="w", encoding="utf-8") as file:
        json.dump(expense_list, file, indent=4)


# Load expense records from expenses.json using Python's json.load.
# Returns an empty list if the file is missing or damaged.
def load_expenses_json():
    if not os.path.exists(EXPENSES_FILE):
        return []

    try:
        with open(EXPENSES_FILE, mode="r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(data, list):
        return []

    records = []
    for item in data:
        if not isinstance(item, dict):
            continue
        expense_id = str(item.get("expense_id", "")).strip()
        if expense_id == "":
            continue
        try:
            amount = float(item.get("amount", 0))
        except ValueError:
            amount = 0.0
        record = {
            "expense_id": expense_id,
            "category": str(item.get("category", "")).strip(),
            "description": str(item.get("description", "")).strip(),
            "date": str(item.get("date", "")).strip(),
            "amount": amount,
        }
        records.append(record)

    return records


# Save registered users and the active user ID to users.json.
def save_users_json(users_list, active_user_id):
    payload = {
        "active_user_id": active_user_id,
        "users": users_list,
    }
    with open(USERS_FILE, mode="w", encoding="utf-8") as file:
        json.dump(payload, file, indent=4)


# Load registered users and the active user ID from users.json.
def load_users_json():
    if not os.path.exists(USERS_FILE):
        return [], ""

    try:
        with open(USERS_FILE, mode="r", encoding="utf-8") as file:
            payload = json.load(file)
    except (OSError, json.JSONDecodeError):
        return [], ""

    if not isinstance(payload, dict):
        return [], ""

    users_list = []
    raw_users = payload.get("users", [])
    for item in raw_users:
        if not isinstance(item, dict):
            continue
        user_id = str(item.get("user_id", "")).strip()
        if user_id == "":
            continue
        user = {
            "user_id": user_id,
            "name": str(item.get("name", "")).strip(),
            "contact": str(item.get("contact", "")).strip(),
        }
        users_list.append(user)

    active_user_id = str(payload.get("active_user_id", "")).strip()
    return users_list, active_user_id


# Save monthly spending limits (YYYY-MM -> limit amount) to budgets.json.
def save_budgets_json(budgets_dict):
    with open(BUDGETS_FILE, mode="w", encoding="utf-8") as file:
        json.dump(budgets_dict, file, indent=4)


# Load monthly spending limits from budgets.json.
def load_budgets_json():
    if not os.path.exists(BUDGETS_FILE):
        return {}

    try:
        with open(BUDGETS_FILE, mode="r", encoding="utf-8") as file:
            raw_budgets = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}

    if not isinstance(raw_budgets, dict):
        return {}

    budgets = {}
    for month_key in raw_budgets:
        amount = parse_positive_amount(raw_budgets[month_key])
        if amount is not None:
            budgets[month_key] = amount
    return budgets


# Save all four data structures to disk in one simple call.
def save_all_data(users_list, active_user_id, income_list, expense_list, budgets_dict):
    save_users_json(users_list, active_user_id)
    save_income_csv(income_list)
    save_expenses_json(expense_list)
    save_budgets_json(budgets_dict)


# Load all previously saved records from disk in one simple call.
def load_all_data():
    users_list, active_user_id = load_users_json()
    income_list = load_income_csv()
    expense_list = load_expenses_json()
    budgets_dict = load_budgets_json()
    return users_list, active_user_id, income_list, expense_list, budgets_dict


# ================= SECTION A: USER AND INCOME MANAGEMENT =================

# Find the index of a user by User ID (case-insensitive). Returns -1 if absent.
def find_user_index(users_list, user_id):
    target = user_id.strip().lower()
    for index in range(len(users_list)):
        if users_list[index]["user_id"].strip().lower() == target:
            return index
    return -1


# Return the active user dictionary, or None if no user is active yet.
def get_active_user(users_list, active_user_id):
    index = find_user_index(users_list, active_user_id)
    if index >= 0:
        return users_list[index]
    return None


# A1. Register a new user with User ID, Name, and Contact Number.
def register_user(users_list, user_id, name, contact):
    clean_id = user_id.strip()
    clean_name = name.strip()
    clean_contact = contact.strip()

    if clean_id == "":
        return False, "User ID cannot be empty."
    if clean_name == "":
        return False, "Name cannot be empty."
    if not is_valid_contact(clean_contact):
        return False, "Contact number must contain 7 to 15 digits."
    if find_user_index(users_list, clean_id) >= 0:
        return False, "That User ID is already registered."

    new_user = {
        "user_id": clean_id,
        "name": clean_name,
        "contact": clean_contact,
    }
    users_list.append(new_user)
    return True, f"User '{clean_name}' ({clean_id}) registered successfully."


# Display all registered users in a neat aligned table.
def display_users(users_list, active_user_id):
    if len(users_list) == 0:
        print("  No users registered yet.")
        return

    print()
    print(f"{'User ID':<12} {'Name':<24} {'Contact Number':<18} {'Status':<10}")
    print_line()
    for user in users_list:
        status = "-"
        if user["user_id"] == active_user_id:
            status = "ACTIVE"
        name_text = shorten_text(user["name"], 22)
        print(f"{user['user_id']:<12} {name_text:<24} {user['contact']:<18} {status:<10}")
    print_line()


# Find the index of an income record by Income ID. Returns -1 if not found.
def find_income_index(income_list, income_id):
    target = income_id.strip().lower()
    for index in range(len(income_list)):
        if income_list[index]["income_id"].strip().lower() == target:
            return index
    return -1


# A2. Record a new income entry with Income ID, Source, Date, and Amount.
def add_income(income_list, income_id, source, date_text, amount):
    clean_id = income_id.strip()
    clean_source = source.strip()
    clean_date = date_text.strip()

    if clean_id == "":
        return False, "Income ID cannot be empty."
    if find_income_index(income_list, clean_id) >= 0:
        return False, "That Income ID already exists."
    if clean_source == "":
        return False, "Income source cannot be empty."
    if not is_valid_date(clean_date):
        return False, "Date must be in YYYY-MM-DD format."
    if amount is None or amount <= 0:
        return False, "Amount must be a positive number."

    record = {
        "income_id": clean_id,
        "source": clean_source,
        "date": clean_date,
        "amount": round(float(amount), 2),
    }
    income_list.append(record)
    return True, f"Income '{clean_id}' added ({format_money(record['amount'])})."


# A3. Display the complete income history in an aligned table.
def display_income_history(income_list):
    if len(income_list) == 0:
        print("  No income records found.")
        return

    print()
    print(f"{'Income ID':<12} {'Source':<20} {'Date':<14} {'Amount':>16}")
    print_line()
    for record in income_list:
        source_text = shorten_text(record["source"], 18)
        money_text = format_money(record["amount"])
        print(f"{record['income_id']:<12} {source_text:<20} {record['date']:<14} {money_text:>16}")
    print_line()
    total = calculate_total_income(income_list)
    print(f"{'TOTAL INCOME':<48} {format_money(total):>16}")


# A4. Update an existing income record found by Income ID.
def update_income(income_list, income_id, new_source, new_date, new_amount):
    index = find_income_index(income_list, income_id)
    if index < 0:
        return False, f"Income ID '{income_id}' not found."

    if new_source.strip() == "":
        return False, "Income source cannot be empty."
    if not is_valid_date(new_date):
        return False, "Date must be in YYYY-MM-DD format."
    if new_amount is None or new_amount <= 0:
        return False, "Amount must be a positive number."

    income_list[index]["source"] = new_source.strip()
    income_list[index]["date"] = new_date.strip()
    income_list[index]["amount"] = round(float(new_amount), 2)
    return True, f"Income record '{income_list[index]['income_id']}' updated."


# Filter income records for one specific month (YYYY-MM).
def get_income_for_month(income_list, month_text):
    matched = []
    for record in income_list:
        if record["date"].startswith(month_text):
            matched.append(record)
    return matched


# A5. Calculate total income (all records, or only one month if provided).
def calculate_total_income(income_list, month_text=None):
    records = income_list
    if month_text is not None:
        records = get_income_for_month(income_list, month_text)

    total = 0.0
    for record in records:
        total = total + float(record["amount"])
    return round(total, 2)


# A6. Group income totals by source (e.g., {"Salary": 28000.0, "Bonus": 5000.0}).
def calculate_source_wise_income(income_list, month_text=None):
    records = income_list
    if month_text is not None:
        records = get_income_for_month(income_list, month_text)

    totals = {}
    for record in records:
        source = record["source"]
        if source not in totals:
            totals[source] = 0.0
        totals[source] = totals[source] + float(record["amount"])

    # Convert dictionary to list of (source, total) pairs so we can sort highest first.
    pairs = []
    for source in totals:
        pairs.append((source, round(totals[source], 2)))
    pairs.sort(key=get_pair_amount, reverse=True)
    return pairs


# Print source-wise income in a neat aligned table.
def display_source_wise_income(income_list, month_text=None):
    pairs = calculate_source_wise_income(income_list, month_text)
    if len(pairs) == 0:
        print("  No income records to group by source.")
        return

    print()
    print(f"{'Income Source':<30} {'Total Amount':>18}")
    print_line()
    for pair in pairs:
        source_name = shorten_text(pair[0], 28)
        money_text = format_money(pair[1])
        print(f"{source_name:<30} {money_text:>18}")
    print_line()


# ================= SECTION B: EXPENSE MANAGEMENT =================

# Find the index of an expense record by Expense ID. Returns -1 if not found.
def find_expense_index(expense_list, expense_id):
    target = expense_id.strip().lower()
    for index in range(len(expense_list)):
        if expense_list[index]["expense_id"].strip().lower() == target:
            return index
    return -1


# B1. Record a new expense with Expense ID, Category, Description, Date, Amount.
def add_expense(expense_list, expense_id, category, description, date_text, amount):
    clean_id = expense_id.strip()
    clean_category = category.strip()
    clean_description = description.strip()
    clean_date = date_text.strip()

    if clean_id == "":
        return False, "Expense ID cannot be empty."
    if find_expense_index(expense_list, clean_id) >= 0:
        return False, "That Expense ID already exists."
    if clean_category == "":
        return False, "Category cannot be empty."
    if clean_description == "":
        return False, "Description cannot be empty."
    if not is_valid_date(clean_date):
        return False, "Date must be in YYYY-MM-DD format."
    if amount is None or amount <= 0:
        return False, "Amount must be a positive number."

    record = {
        "expense_id": clean_id,
        "category": clean_category,
        "description": clean_description,
        "date": clean_date,
        "amount": round(float(amount), 2),
    }
    expense_list.append(record)
    return True, f"Expense '{clean_id}' added ({format_money(record['amount'])})."


# B2. Display all expenses in a clean aligned table.
# Marks expenses belonging to any month that exceeded its budget limit.
def display_expenses(expense_list, budgets_dict):
    if len(expense_list) == 0:
        print("  No expense records found.")
        return

    exceeded_months = find_exceeded_months(expense_list, budgets_dict)

    print()
    print(f"{'ID':<9} {'Category':<13} {'Description':<21} {'Date':<11} {'Amount':>13} {'Flag':<6}")
    print_line()
    total = 0.0
    for record in expense_list:
        total = total + float(record["amount"])
        month_key = record["date"][:7]
        flag = ""
        if month_key in exceeded_months:
            flag = "OVER!"

        cat_text = shorten_text(record["category"], 12)
        desc_text = shorten_text(record["description"], 20)
        money_text = format_money(record["amount"])
        print(f"{record['expense_id']:<9} {cat_text:<13} {desc_text:<21} {record['date']:<11} {money_text:>13} {flag:<6}")

    print_line()
    print(f"{'TOTAL EXPENSES':<57} {format_money(total):>13}")
    if len(exceeded_months) > 0:
        print("  Note: Rows marked 'OVER!' are in a month that exceeded its budget limit.")


# B3. Search expenses by Expense ID or Category (case-insensitive substring match).
def search_expenses(expense_list, keyword):
    term = keyword.strip().lower()
    results = []
    for record in expense_list:
        id_match = term in record["expense_id"].lower()
        category_match = term in record["category"].lower()
        if id_match or category_match:
            results.append(record)
    return results


# B4a. Update an existing expense record by Expense ID.
def update_expense(expense_list, expense_id, new_category, new_description, new_date, new_amount):
    index = find_expense_index(expense_list, expense_id)
    if index < 0:
        return False, f"Expense ID '{expense_id}' not found."

    if new_category.strip() == "":
        return False, "Category cannot be empty."
    if new_description.strip() == "":
        return False, "Description cannot be empty."
    if not is_valid_date(new_date):
        return False, "Date must be in YYYY-MM-DD format."
    if new_amount is None or new_amount <= 0:
        return False, "Amount must be a positive number."

    expense_list[index]["category"] = new_category.strip()
    expense_list[index]["description"] = new_description.strip()
    expense_list[index]["date"] = new_date.strip()
    expense_list[index]["amount"] = round(float(new_amount), 2)
    return True, f"Expense '{expense_list[index]['expense_id']}' updated."


# B4b. Delete an existing expense record by Expense ID.
def delete_expense(expense_list, expense_id):
    index = find_expense_index(expense_list, expense_id)
    if index < 0:
        return False, f"Expense ID '{expense_id}' not found."

    removed = expense_list.pop(index)
    return True, f"Expense '{removed['expense_id']}' deleted."


# B5. Set a monthly spending limit for a given month (YYYY-MM).
def set_monthly_budget(budgets_dict, month_text, limit_amount):
    clean_month = month_text.strip()
    if not is_valid_month(clean_month):
        return False, "Month must be in YYYY-MM format."
    if limit_amount is None or limit_amount <= 0:
        return False, "Limit must be a positive number."

    budgets_dict[clean_month] = round(float(limit_amount), 2)
    return True, f"Monthly budget for {clean_month} set to {format_money(budgets_dict[clean_month])}."


# Filter expense records for a specific month (YYYY-MM).
def get_expenses_for_month(expense_list, month_text):
    matched = []
    for record in expense_list:
        if record["date"].startswith(month_text):
            matched.append(record)
    return matched


# Check whether spending for one month is within or over its budget limit.
def check_budget_status(expense_list, budgets_dict, month_text):
    spent = calculate_total_expenses(expense_list, month_text)

    if month_text not in budgets_dict:
        return {
            "month": month_text,
            "limit": None,
            "spent": spent,
            "difference": 0.0,
            "is_exceeded": False,
            "status_text": "No Limit Set",
        }

    limit = float(budgets_dict[month_text])
    difference = round(limit - spent, 2)
    if spent > limit:
        return {
            "month": month_text,
            "limit": limit,
            "spent": spent,
            "difference": round(spent - limit, 2),
            "is_exceeded": True,
            "status_text": "BUDGET EXCEEDED",
        }
    else:
        return {
            "month": month_text,
            "limit": limit,
            "spent": spent,
            "difference": difference,
            "is_exceeded": False,
            "status_text": "Within Budget",
        }


# B6. Find every month whose total spending exceeded its monthly budget limit.
def find_exceeded_months(expense_list, budgets_dict):
    exceeded = []
    for month_key in budgets_dict:
        status = check_budget_status(expense_list, budgets_dict, month_key)
        if status["is_exceeded"]:
            exceeded.append(month_key)
    exceeded.sort()
    return exceeded


# Display all configured budgets and list expenses inside exceeded months.
def display_budget_alerts(expense_list, budgets_dict):
    if len(budgets_dict) == 0:
        print("  No monthly budget limits set yet.")
        return

    print()
    print(f"{'Month':<10} {'Limit':>14} {'Spent':>14} {'Remaining/Over':>16} {'Status':<16}")
    print_line()
    month_keys = sorted(budgets_dict.keys())
    for month_key in month_keys:
        status = check_budget_status(expense_list, budgets_dict, month_key)
        if status["is_exceeded"]:
            diff_text = "-" + format_money(status["difference"])
        else:
            diff_text = format_money(status["difference"])
        print(
            f"{month_key:<10} "
            f"{format_money(status['limit']):>14} "
            f"{format_money(status['spent']):>14} "
            f"{diff_text:>16} "
            f"{status['status_text']:<16}"
        )
    print_line()

    exceeded_months = find_exceeded_months(expense_list, budgets_dict)
    if len(exceeded_months) == 0:
        print("  All configured months are safely within their budget limits!")
        return

    print("\n  ALERT: Expenses from exceeded month(s):")
    for month_key in exceeded_months:
        month_expenses = get_expenses_for_month(expense_list, month_key)
        print(f"\n  Month {month_key} exceeded its limit:")
        for record in month_expenses:
            print(
                f"    - {record['expense_id']} | {record['date']} | "
                f"{record['category']:<12} | {format_money(record['amount']):>13} | "
                f"{record['description']}"
            )


# ================= SECTION C: FINANCIAL ANALYTICS =================

# C1. Group expenses by category and return the top 3 categories (highest first).
def get_top_spending_categories(expense_list, month_text=None):
    records = expense_list
    if month_text is not None:
        records = get_expenses_for_month(expense_list, month_text)

    totals = {}
    for record in records:
        category = record["category"]
        if category not in totals:
            totals[category] = 0.0
        totals[category] = totals[category] + float(record["amount"])

    # Turn the dictionary into a list of (category, total) pairs and sort descending.
    pairs = []
    for category in totals:
        pairs.append((category, round(totals[category], 2)))
    pairs.sort(key=get_pair_amount, reverse=True)

    return pairs[:3]


# Display the top 3 spending categories in a ranked table.
def display_top_categories(expense_list, month_text=None):
    top_pairs = get_top_spending_categories(expense_list, month_text)
    if len(top_pairs) == 0:
        print("  No expenses available to rank categories.")
        return

    print()
    print(f"{'Rank':<6} {'Category':<25} {'Total Spent':>18}")
    print_line()
    rank = 1
    for pair in top_pairs:
        category_name = shorten_text(pair[0], 23)
        print(f"#{rank:<5} {category_name:<25} {format_money(pair[1]):>18}")
        rank = rank + 1
    print_line()


# C2. Calculate total expenses (all records, or for a chosen YYYY-MM month).
def calculate_total_expenses(expense_list, month_text=None):
    records = expense_list
    if month_text is not None:
        records = get_expenses_for_month(expense_list, month_text)

    total = 0.0
    for record in records:
        total = total + float(record["amount"])
    return round(total, 2)


# C3. Calculate total savings = Total Income - Total Expenses.
def calculate_total_savings(income_list, expense_list, month_text=None):
    total_income = calculate_total_income(income_list, month_text)
    total_expenses = calculate_total_expenses(expense_list, month_text)
    return round(total_income - total_expenses, 2)


# C4. Identify the single highest expense transaction (returns None if empty).
def find_highest_expense(expense_list, month_text=None):
    records = expense_list
    if month_text is not None:
        records = get_expenses_for_month(expense_list, month_text)

    if len(records) == 0:
        return None

    highest = records[0]
    for record in records[1:]:
        if float(record["amount"]) > float(highest["amount"]):
            highest = record
    return highest


# C5. Calculate average daily expense safely (avoids division by zero when empty).
# Divides total expenses by the number of unique days that have expenses.
def calculate_average_daily_expense(expense_list, month_text=None):
    records = expense_list
    if month_text is not None:
        records = get_expenses_for_month(expense_list, month_text)

    if len(records) == 0:
        return 0.0, 0

    unique_dates = []
    total = 0.0
    for record in records:
        total = total + float(record["amount"])
        if record["date"] not in unique_dates:
            unique_dates.append(record["date"])

    day_count = len(unique_dates)
    if day_count == 0:
        return 0.0, 0

    average = round(total / day_count, 2)
    return average, day_count


# C6. Compare total income vs. total expenditure side-by-side.
def compare_income_and_expenses(income_list, expense_list, month_text=None):
    total_income = calculate_total_income(income_list, month_text)
    total_expenses = calculate_total_expenses(expense_list, month_text)
    difference = round(total_income - total_expenses, 2)

    if difference > 0:
        status = "SURPLUS (Saving Money)"
    elif difference < 0:
        status = "DEFICIT (Spending More Than Income)"
    else:
        status = "BALANCED"

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "difference": difference,
        "status": status,
    }


# Display the side-by-side income vs. expenditure comparison.
def display_income_vs_expenses(income_list, expense_list, month_text=None):
    comp = compare_income_and_expenses(income_list, expense_list, month_text)
    label = "ALL-TIME"
    if month_text is not None:
        label = month_text

    print()
    print(f"Income vs. Expenditure ({label})")
    print_line()
    print(f"{'Total Income':<28} {format_money(comp['total_income']):>18}")
    print(f"{'Total Expenses':<28} {format_money(comp['total_expenses']):>18}")
    print(f"{'Difference (Savings)':<28} {format_money(comp['difference']):>18}")
    print(f"{'Status':<28} {comp['status']}")
    print_line()


# ================= REPORT BUILDER & SAVER (SECTION D4 & D5) =================

# D4. Build a clean, formatted monthly budget report string for any month.
def build_monthly_report_text(users_list, active_user_id, income_list, expense_list, budgets_dict, month_text):
    active_user = get_active_user(users_list, active_user_id)
    month_income = get_income_for_month(income_list, month_text)
    month_expenses = get_expenses_for_month(expense_list, month_text)
    source_pairs = calculate_source_wise_income(income_list, month_text)
    top_categories = get_top_spending_categories(expense_list, month_text)
    highest = find_highest_expense(expense_list, month_text)
    avg_daily, active_days = calculate_average_daily_expense(expense_list, month_text)
    comp = compare_income_and_expenses(income_list, expense_list, month_text)
    all_time_savings = calculate_total_savings(income_list, expense_list)
    budget_status = check_budget_status(expense_list, budgets_dict, month_text)

    lines = []
    lines.append("=" * 68)
    lines.append("          BUDGETBUDDY - MONTHLY FINANCIAL BUDGET REPORT")
    lines.append("=" * 68)
    lines.append(f"Report Month : {month_text}")
    lines.append("")

    # User info
    lines.append("1. USER DETAILS")
    lines.append("-" * 68)
    if active_user is not None:
        lines.append(f"User ID      : {active_user['user_id']}")
        lines.append(f"Name         : {active_user['name']}")
        lines.append(f"Contact      : {active_user['contact']}")
    else:
        lines.append("No active user registered.")
    lines.append("")

    # Budget status
    lines.append("2. BUDGET STATUS")
    lines.append("-" * 68)
    if budget_status["limit"] is not None:
        lines.append(f"Monthly Limit: {format_money(budget_status['limit'])}")
        lines.append(f"Total Spent  : {format_money(budget_status['spent'])}")
        if budget_status["is_exceeded"]:
            lines.append(f"Exceeded By  : {format_money(budget_status['difference'])}")
        else:
            lines.append(f"Remaining    : {format_money(budget_status['difference'])}")
        lines.append(f"Status       : {budget_status['status_text']}")
    else:
        lines.append(f"Monthly Limit: Not set for {month_text}")
        lines.append(f"Total Spent  : {format_money(budget_status['spent'])}")
        lines.append("Status       : No Limit Set")
    lines.append("")

    # Income summary
    lines.append(f"3. INCOME SUMMARY ({month_text})")
    lines.append("-" * 68)
    lines.append(f"Total Monthly Income : {format_money(comp['total_income'])}")
    if len(source_pairs) > 0:
        lines.append("Source-wise Income:")
        for pair in source_pairs:
            lines.append(f"  - {pair[0]:<22} {format_money(pair[1]):>16}")
    else:
        lines.append("No income records for this month.")

    if len(month_income) > 0:
        lines.append("Income Entries:")
        for record in month_income:
            lines.append(
                f"  {record['income_id']:<10} | {record['date']} | "
                f"{record['source']:<16} | {format_money(record['amount']):>14}"
            )
    lines.append("")

    # Expense summary
    lines.append(f"4. EXPENSE SUMMARY ({month_text})")
    lines.append("-" * 68)
    lines.append(f"Total Monthly Expenses: {format_money(comp['total_expenses'])}")
    lines.append(f"Average Daily Expense : {format_money(avg_daily)} ({active_days} active day(s))")
    if highest is not None:
        lines.append(
            f"Highest Expense       : {highest['expense_id']} - {highest['category']} "
            f"({highest['description']}) = {format_money(highest['amount'])}"
        )
    else:
        lines.append("Highest Expense       : None")

    if len(top_categories) > 0:
        lines.append("Top 3 Spending Categories:")
        rank = 1
        for pair in top_categories:
            lines.append(f"  {rank}. {pair[0]:<22} {format_money(pair[1]):>16}")

    if len(month_expenses) > 0:
        lines.append("Expense Entries:")
        for record in month_expenses:
            lines.append(
                f"  {record['expense_id']:<10} | {record['date']} | "
                f"{record['category']:<12} | {format_money(record['amount']):>13} | "
                f"{record['description']}"
            )
    else:
        lines.append("No expense records for this month.")
    lines.append("")

    # Savings summary
    lines.append("5. TOTAL SAVINGS & COMPARISON")
    lines.append("-" * 68)
    lines.append(f"Monthly Income   : {format_money(comp['total_income'])}")
    lines.append(f"Monthly Expenses : {format_money(comp['total_expenses'])}")
    lines.append(f"Monthly Savings  : {format_money(comp['difference'])} ({comp['status']})")
    lines.append(f"All-Time Savings : {format_money(all_time_savings)}")
    lines.append("")
    lines.append("=" * 68)
    lines.append("End of Report - Generated by BudgetBuddy")
    lines.append("=" * 68)

    return "\n".join(lines) + "\n"


# D5. Save the formatted monthly budget report to budget_report.txt.
def save_report_txt(report_text):
    with open(REPORT_FILE, mode="w", encoding="utf-8") as file:
        file.write(report_text)
    return REPORT_FILE


# ================= DEMO SAMPLE DATA =================

# Return ready-made sample data so you can demonstrate all features fast.
# Month 2026-12 intentionally exceeds its budget limit to show alerts!
def create_sample_data():
    users_list = [
        {"user_id": "U001", "name": "Aarav Sharma", "contact": "9876543210"},
        {"user_id": "U002", "name": "Diya Nair", "contact": "9123456780"},
    ]
    active_user_id = "U001"

    income_list = [
        {"income_id": "INC001", "source": "Salary", "date": "2026-12-01", "amount": 25000.0},
        {"income_id": "INC002", "source": "Freelance", "date": "2026-12-08", "amount": 6000.0},
        {"income_id": "INC003", "source": "Scholarship", "date": "2026-12-15", "amount": 5000.0},
        {"income_id": "INC004", "source": "Salary", "date": "2026-11-01", "amount": 25000.0},
        {"income_id": "INC005", "source": "Tutoring", "date": "2026-11-18", "amount": 4000.0},
    ]

    expense_list = [
        {"expense_id": "EXP001", "category": "Rent", "description": "PG monthly rent", "date": "2026-12-02", "amount": 9500.0},
        {"expense_id": "EXP002", "category": "Food", "description": "Groceries and meals", "date": "2026-12-05", "amount": 4200.0},
        {"expense_id": "EXP003", "category": "Transport", "description": "Metro pass and cabs", "date": "2026-12-07", "amount": 1800.0},
        {"expense_id": "EXP004", "category": "Education", "description": "Python textbook", "date": "2026-12-10", "amount": 2400.0},
        {"expense_id": "EXP005", "category": "Shopping", "description": "Jacket and shoes", "date": "2026-12-14", "amount": 4600.0},
        {"expense_id": "EXP006", "category": "Food", "description": "Team dinner", "date": "2026-12-20", "amount": 2500.0},
        {"expense_id": "EXP007", "category": "Rent", "description": "PG monthly rent", "date": "2026-11-02", "amount": 9500.0},
        {"expense_id": "EXP008", "category": "Food", "description": "Groceries", "date": "2026-11-12", "amount": 3600.0},
        {"expense_id": "EXP009", "category": "Utilities", "description": "Wi-Fi and phone bill", "date": "2026-11-19", "amount": 1200.0},
    ]

    budgets_dict = {
        "2026-12": 22000.0,  # Spent 25,000 -> exceeds limit by Rs. 3,000!
        "2026-11": 20000.0,  # Spent 14,300 -> safely within limit!
    }

    return users_list, active_user_id, income_list, expense_list, budgets_dict


# ================= MENUS & MAIN PROGRAM LOOP =================

# Sub-menu for Section A: User and Income Management.
def menu_section_a(users_list, active_user_id, income_list, expense_list, budgets_dict):
    while True:
        print_banner("SECTION A: USER AND INCOME MANAGEMENT")
        active_user = get_active_user(users_list, active_user_id)
        if active_user is not None:
            print(f"  Active User: {active_user['name']} ({active_user['user_id']})")
        else:
            print("  Active User: None")

        print()
        print("  1. Register new user")
        print("  2. View users / switch active user")
        print("  3. Record new income")
        print("  4. Display income history")
        print("  5. Update income record by Income ID")
        print("  6. Display total income")
        print("  7. Display source-wise income")
        print("  0. Back to Main Menu")
        print_line()

        choice = input("Enter choice (0-7): ").strip()

        if choice == "0":
            return active_user_id

        elif choice == "1":
            user_id = input("Enter User ID: ")
            name = input("Enter Full Name: ")
            contact = input("Enter Contact Number: ")
            ok, msg = register_user(users_list, user_id, name, contact)
            print("  " + msg)
            if ok:
                active_user_id = user_id.strip()
                save_users_json(users_list, active_user_id)
                print("  (Saved to users.json and set as active user.)")
            pause()

        elif choice == "2":
            display_users(users_list, active_user_id)
            if len(users_list) > 0:
                answer = input("\nDo you want to switch active user? (y/n): ").strip().lower()
                if answer == "y":
                    target_id = input("Enter User ID to activate: ").strip()
                    idx = find_user_index(users_list, target_id)
                    if idx >= 0:
                        active_user_id = users_list[idx]["user_id"]
                        save_users_json(users_list, active_user_id)
                        print(f"  Active user switched to {users_list[idx]['name']}.")
                    else:
                        print("  User ID not found.")
            pause()

        elif choice == "3":
            income_id = input("Enter Income ID (e.g., INC001): ")
            source = input("Enter Source (e.g., Salary, Freelance): ")
            date_text = ask_valid_date("Enter Date (YYYY-MM-DD): ")
            amount = ask_positive_amount("Enter Amount (Rs.): ")
            ok, msg = add_income(income_list, income_id, source, date_text, amount)
            print("  " + msg)
            if ok:
                save_income_csv(income_list)
                print("  (Saved to income.csv)")
            pause()

        elif choice == "4":
            display_income_history(income_list)
            pause()

        elif choice == "5":
            display_income_history(income_list)
            if len(income_list) == 0:
                pause()
                continue
            income_id = input("\nEnter Income ID to update: ").strip()
            if find_income_index(income_list, income_id) < 0:
                print(f"  Income ID '{income_id}' not found.")
                pause()
                continue
            new_source = input("Enter new Source: ")
            new_date = ask_valid_date("Enter new Date (YYYY-MM-DD): ")
            new_amount = ask_positive_amount("Enter new Amount (Rs.): ")
            ok, msg = update_income(income_list, income_id, new_source, new_date, new_amount)
            print("  " + msg)
            if ok:
                save_income_csv(income_list)
                print("  (Updated income.csv)")
            pause()

        elif choice == "6":
            total = calculate_total_income(income_list)
            print()
            print(f"  Total Income (All Records): {format_money(total)}")
            pause()

        elif choice == "7":
            display_source_wise_income(income_list)
            pause()

        else:
            print("  Invalid choice! Please enter a number between 0 and 7.")


# Sub-menu for Section B: Expense Management.
def menu_section_b(expense_list, budgets_dict):
    while True:
        print_banner("SECTION B: EXPENSE MANAGEMENT")
        print()
        print("  1. Record new expense")
        print("  2. Display all expenses")
        print("  3. Search expenses by Expense ID or Category")
        print("  4. Update expense record by Expense ID")
        print("  5. Delete expense record by Expense ID")
        print("  6. Set monthly spending limit (YYYY-MM)")
        print("  7. Check budget alerts and exceeded months")
        print("  0. Back to Main Menu")
        print_line()

        choice = input("Enter choice (0-7): ").strip()

        if choice == "0":
            break

        elif choice == "1":
            expense_id = input("Enter Expense ID (e.g., EXP001): ")
            category = input("Enter Category (e.g., Food, Rent, Transport): ")
            description = input("Enter Description: ")
            date_text = ask_valid_date("Enter Date (YYYY-MM-DD): ")
            amount = ask_positive_amount("Enter Amount (Rs.): ")
            ok, msg = add_expense(expense_list, expense_id, category, description, date_text, amount)
            print("  " + msg)
            if ok:
                save_expenses_json(expense_list)
                print("  (Saved to expenses.json)")
                month_key = date_text[:7]
                status = check_budget_status(expense_list, budgets_dict, month_key)
                if status["is_exceeded"]:
                    print(
                        f"  ALERT: {month_key} spending ({format_money(status['spent'])}) "
                        f"exceeds limit ({format_money(status['limit'])}) "
                        f"by {format_money(status['difference'])}!"
                    )
            pause()

        elif choice == "2":
            display_expenses(expense_list, budgets_dict)
            pause()

        elif choice == "3":
            keyword = input("Enter Expense ID or Category keyword to search: ")
            results = search_expenses(expense_list, keyword)
            print(f"\n  Found {len(results)} matching expense(s):")
            display_expenses(results, budgets_dict)
            pause()

        elif choice == "4":
            display_expenses(expense_list, budgets_dict)
            if len(expense_list) == 0:
                pause()
                continue
            expense_id = input("\nEnter Expense ID to update: ").strip()
            if find_expense_index(expense_list, expense_id) < 0:
                print(f"  Expense ID '{expense_id}' not found.")
                pause()
                continue
            new_cat = input("Enter new Category: ")
            new_desc = input("Enter new Description: ")
            new_date = ask_valid_date("Enter new Date (YYYY-MM-DD): ")
            new_amount = ask_positive_amount("Enter new Amount (Rs.): ")
            ok, msg = update_expense(expense_list, expense_id, new_cat, new_desc, new_date, new_amount)
            print("  " + msg)
            if ok:
                save_expenses_json(expense_list)
                print("  (Updated expenses.json)")
            pause()

        elif choice == "5":
            display_expenses(expense_list, budgets_dict)
            if len(expense_list) == 0:
                pause()
                continue
            expense_id = input("\nEnter Expense ID to delete: ").strip()
            confirm = input(f"Confirm deleting '{expense_id}'? (y/n): ").strip().lower()
            if confirm == "y":
                ok, msg = delete_expense(expense_list, expense_id)
                print("  " + msg)
                if ok:
                    save_expenses_json(expense_list)
                    print("  (Updated expenses.json)")
            else:
                print("  Delete cancelled.")
            pause()

        elif choice == "6":
            month_text = ask_valid_month("Enter Month (YYYY-MM): ")
            limit_amount = ask_positive_amount("Enter Monthly Spending Limit (Rs.): ")
            ok, msg = set_monthly_budget(budgets_dict, month_text, limit_amount)
            print("  " + msg)
            if ok:
                save_budgets_json(budgets_dict)
                print("  (Saved to budgets.json)")
                status = check_budget_status(expense_list, budgets_dict, month_text)
                if status["is_exceeded"]:
                    print(
                        f"  ALERT: {month_text} already exceeded this limit "
                        f"by {format_money(status['difference'])}!"
                    )
            pause()

        elif choice == "7":
            display_budget_alerts(expense_list, budgets_dict)
            pause()

        else:
            print("  Invalid choice! Please enter a number between 0 and 7.")


# Sub-menu for Section C: Financial Analytics.
def menu_section_c(income_list, expense_list):
    while True:
        print_banner("SECTION C: FINANCIAL ANALYTICS")
        print()
        print("  1. Display top 3 spending categories")
        print("  2. Calculate total monthly expenses (YYYY-MM)")
        print("  3. Calculate total savings (Income - Expenses)")
        print("  4. Identify the highest expense transaction")
        print("  5. Calculate average daily expenses")
        print("  6. Compare income and expenditure side-by-side")
        print("  0. Back to Main Menu")
        print_line()

        choice = input("Enter choice (0-6): ").strip()

        if choice == "0":
            break

        elif choice == "1":
            display_top_categories(expense_list)
            pause()

        elif choice == "2":
            month_text = ask_valid_month("Enter Month (YYYY-MM): ")
            total = calculate_total_expenses(expense_list, month_text)
            print(f"\n  Total Expenses for {month_text}: {format_money(total)}")
            pause()

        elif choice == "3":
            total_income = calculate_total_income(income_list)
            total_expenses = calculate_total_expenses(expense_list)
            savings = calculate_total_savings(income_list, expense_list)
            print()
            print(f"  Total Income   : {format_money(total_income)}")
            print(f"  Total Expenses : {format_money(total_expenses)}")
            print(f"  Total Savings  : {format_money(savings)}")
            pause()

        elif choice == "4":
            highest = find_highest_expense(expense_list)
            if highest is None:
                print("\n  No expense records found.")
            else:
                print("\n  Highest Single Expense Transaction:")
                print_line()
                print(f"  Expense ID  : {highest['expense_id']}")
                print(f"  Category    : {highest['category']}")
                print(f"  Description : {highest['description']}")
                print(f"  Date        : {highest['date']}")
                print(f"  Amount      : {format_money(highest['amount'])}")
                print_line()
            pause()

        elif choice == "5":
            average, day_count = calculate_average_daily_expense(expense_list)
            print()
            print(f"  Active Expense Days   : {day_count}")
            print(f"  Average Daily Expense : {format_money(average)}")
            if day_count == 0:
                print("  (Empty data handled safely - no division by zero!)")
            pause()

        elif choice == "6":
            display_income_vs_expenses(income_list, expense_list)
            pause()

        else:
            print("  Invalid choice! Please enter a number between 0 and 6.")


# Sub-menu for Section D: Reports and Data Management.
def menu_section_d(users_list, active_user_id, income_list, expense_list, budgets_dict):
    while True:
        print_banner("SECTION D: REPORTS AND DATA MANAGEMENT")
        print()
        print("  1. Save income (income.csv) & expenses/users/budgets (JSON)")
        print("  2. Reload saved financial records from files")
        print("  3. Display monthly budget report on screen")
        print("  4. Save formatted text report to budget_report.txt")
        print("  5. Show saved file status")
        print("  0. Back to Main Menu")
        print_line()

        choice = input("Enter choice (0-5): ").strip()

        if choice == "0":
            return users_list, active_user_id, income_list, expense_list, budgets_dict

        elif choice == "1":
            save_all_data(users_list, active_user_id, income_list, expense_list, budgets_dict)
            print("\n  Saved successfully:")
            print("    - income.csv")
            print("    - expenses.json")
            print("    - users.json")
            print("    - budgets.json")
            pause()

        elif choice == "2":
            users_list, active_user_id, income_list, expense_list, budgets_dict = load_all_data()
            print("\n  Reloaded saved data from disk!")
            print(f"    - Users   : {len(users_list)}")
            print(f"    - Income  : {len(income_list)}")
            print(f"    - Expenses: {len(expense_list)}")
            print(f"    - Budgets : {len(budgets_dict)}")
            pause()

        elif choice == "3":
            month_text = ask_valid_month("Enter Month for Report (YYYY-MM): ")
            report = build_monthly_report_text(
                users_list, active_user_id, income_list, expense_list, budgets_dict, month_text
            )
            print()
            print(report)
            pause()

        elif choice == "4":
            month_text = ask_valid_month("Enter Month for budget_report.txt (YYYY-MM): ")
            report = build_monthly_report_text(
                users_list, active_user_id, income_list, expense_list, budgets_dict, month_text
            )
            saved_path = save_report_txt(report)
            print(f"\n  Report saved successfully to:\n  {saved_path}")
            pause()

        elif choice == "5":
            print()
            print(f"{'File Name':<22} {'Exists?':<10} {'Records':<15}")
            print_line()
            income_status = "Yes" if os.path.exists(INCOME_FILE) else "No"
            expense_status = "Yes" if os.path.exists(EXPENSES_FILE) else "No"
            users_status = "Yes" if os.path.exists(USERS_FILE) else "No"
            budgets_status = "Yes" if os.path.exists(BUDGETS_FILE) else "No"
            report_status = "Yes" if os.path.exists(REPORT_FILE) else "No"
            print(f"{'income.csv':<22} {income_status:<10} {len(income_list)} record(s)")
            print(f"{'expenses.json':<22} {expense_status:<10} {len(expense_list)} record(s)")
            print(f"{'users.json':<22} {users_status:<10} {len(users_list)} user(s)")
            print(f"{'budgets.json':<22} {budgets_status:<10} {len(budgets_dict)} limit(s)")
            print(f"{'budget_report.txt':<22} {report_status:<10} Text report")
            print_line()
            pause()

        else:
            print("  Invalid choice! Please enter a number between 0 and 5.")


# Main entry point: load saved data on startup and run the main menu loop.
def main():
    # Automatically load any previously saved data when the app starts.
    users_list, active_user_id, income_list, expense_list, budgets_dict = load_all_data()

    while True:
        print_banner("BUDGETBUDDY - PERSONAL FINANCE & EXPENSE TRACKER")

        # Show a quick one-line summary at the top of the main menu.
        active_user = get_active_user(users_list, active_user_id)
        if active_user is not None:
            user_label = f"{active_user['name']} ({active_user['user_id']})"
        else:
            user_label = "None"

        total_inc = calculate_total_income(income_list)
        total_exp = calculate_total_expenses(expense_list)
        savings = calculate_total_savings(income_list, expense_list)
        exceeded = find_exceeded_months(expense_list, budgets_dict)

        print(f"  User: {user_label}")
        print(
            f"  Income: {format_money(total_inc)}  |  "
            f"Expenses: {format_money(total_exp)}  |  "
            f"Savings: {format_money(savings)}"
        )
        if len(exceeded) > 0:
            print(f"  ALERT: Budget exceeded in month(s): {', '.join(exceeded)}")
        print_line()

        print("  1. Section A - Users & Income Management")
        print("  2. Section B - Expenses & Budget Management")
        print("  3. Section C - Financial Analytics")
        print("  4. Section D - Reports & Data Management")
        print("  5. Load Sample Data (Quick Demo)")
        print("  0. Save & Exit")
        print_line()

        choice = input("Enter choice (0-5): ").strip()

        if choice == "1":
            active_user_id = menu_section_a(
                users_list, active_user_id, income_list, expense_list, budgets_dict
            )

        elif choice == "2":
            menu_section_b(expense_list, budgets_dict)

        elif choice == "3":
            menu_section_c(income_list, expense_list)

        elif choice == "4":
            users_list, active_user_id, income_list, expense_list, budgets_dict = menu_section_d(
                users_list, active_user_id, income_list, expense_list, budgets_dict
            )

        elif choice == "5":
            has_data = len(users_list) > 0 or len(income_list) > 0 or len(expense_list) > 0
            if has_data:
                confirm = input("Replace current records with demo sample data? (y/n): ").strip().lower()
                if confirm != "y":
                    print("  Cancelled. Existing data kept.")
                    pause()
                    continue

            users_list, active_user_id, income_list, expense_list, budgets_dict = create_sample_data()
            save_all_data(users_list, active_user_id, income_list, expense_list, budgets_dict)
            print("\n  Sample data loaded and saved to income.csv, expenses.json, users.json, budgets.json!")
            print("  (Month 2026-12 intentionally exceeds its limit to demonstrate budget alerts.)")
            pause()

        elif choice == "0":
            save_all_data(users_list, active_user_id, income_list, expense_list, budgets_dict)
            print("\nAll data saved. Thank you for using BudgetBuddy!")
            break

        else:
            print("  Invalid choice! Please enter a number between 0 and 5.")


# Only run main() when this file is executed directly (`python budget_buddy.py`).
if __name__ == "__main__":
    main()
