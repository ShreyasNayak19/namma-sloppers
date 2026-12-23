"""
expenses.py - Expense CRUD operations, searching, and monthly budget checks.

Contains plain, beginner-friendly functions operating on lists and dictionaries.
"""

from users_income import is_valid_date, is_valid_month, parse_positive_amount


def find_expense_index(expense_list, expense_id):
    """Return index of expense matching expense_id (case-insensitive), or -1."""
    target = str(expense_id).strip().lower()
    for index, record in enumerate(expense_list):
        if record["expense_id"].strip().lower() == target:
            return index
    return -1


def add_expense(expense_list, expense_id, category, description, date_text, amount_text):
    """Validate and append a new expense record. Returns (ok, message)."""
    clean_id = str(expense_id).strip()
    clean_category = str(category).strip()
    clean_description = str(description).strip()
    clean_date = str(date_text).strip()

    if not clean_id:
        return False, "Expense ID cannot be empty."
    if find_expense_index(expense_list, clean_id) >= 0:
        return False, f"Expense ID '{clean_id}' already exists."
    if not clean_category:
        return False, "Expense category cannot be empty."
    if not clean_description:
        return False, "Expense description cannot be empty."
    if not is_valid_date(clean_date):
        return False, "Date must be in YYYY-MM-DD format (for example, 2026-12-23)."

    ok, result = parse_positive_amount(amount_text)
    if not ok:
        return False, result

    expense_list.append({
        "expense_id": clean_id,
        "category": clean_category,
        "description": clean_description,
        "date": clean_date,
        "amount": result,
    })
    return True, f"Added expense '{clean_id}' (Rs. {result:,.2f})."


def update_expense(expense_list, expense_id, category, description, date_text, amount_text):
    """Update an existing expense record found by Expense ID. Returns (ok, message)."""
    clean_id = str(expense_id).strip()
    index = find_expense_index(expense_list, clean_id)
    if index < 0:
        return False, f"Expense ID '{clean_id}' not found."

    clean_category = str(category).strip()
    clean_description = str(description).strip()
    clean_date = str(date_text).strip()

    if not clean_category:
        return False, "Expense category cannot be empty."
    if not clean_description:
        return False, "Expense description cannot be empty."
    if not is_valid_date(clean_date):
        return False, "Date must be in YYYY-MM-DD format (for example, 2026-12-23)."

    ok, result = parse_positive_amount(amount_text)
    if not ok:
        return False, result

    expense_list[index]["category"] = clean_category
    expense_list[index]["description"] = clean_description
    expense_list[index]["date"] = clean_date
    expense_list[index]["amount"] = result
    return True, f"Updated expense '{expense_list[index]['expense_id']}'."


def delete_expense(expense_list, expense_id):
    """Delete an expense record by Expense ID. Returns (ok, message)."""
    clean_id = str(expense_id).strip()
    index = find_expense_index(expense_list, clean_id)
    if index < 0:
        return False, f"Expense ID '{clean_id}' not found."
    removed = expense_list.pop(index)
    return True, f"Deleted expense '{removed['expense_id']}'."


def search_expenses(expense_list, query):
    """Search expenses by Expense ID or Category (case-insensitive substring match)."""
    term = str(query).strip().lower()
    if not term:
        return list(expense_list)

    results = []
    for record in expense_list:
        matches_id = term in record["expense_id"].lower()
        matches_category = term in record["category"].lower()
        if matches_id or matches_category:
            results.append(record)
    return results


# ---------------------------------------------------------------------------
# Monthly Budget Limit Functions
# ---------------------------------------------------------------------------

def set_monthly_budget(budgets_dict, month_text, limit_text):
    """Set or update the spending limit for a month (YYYY-MM). Returns (ok, message)."""
    clean_month = str(month_text).strip()
    if not is_valid_month(clean_month):
        return False, "Month must be in YYYY-MM format (for example, 2026-12)."

    ok, result = parse_positive_amount(limit_text)
    if not ok:
        return False, result

    budgets_dict[clean_month] = result
    return True, f"Monthly budget for {clean_month} set to Rs. {result:,.2f}."


def get_monthly_budget(budgets_dict, month_text):
    """Return the budget limit float for month_text, or None if not set."""
    clean_month = str(month_text).strip()
    if clean_month in budgets_dict:
        return float(budgets_dict[clean_month])
    return None


def get_expenses_for_month(expense_list, month_text):
    """Return all expense records whose date starts with month_text (YYYY-MM)."""
    target = str(month_text).strip()
    matching = []
    for record in expense_list:
        if record["date"].startswith(target):
            matching.append(record)
    return matching


def calculate_monthly_total(expense_list, month_text):
    """Calculate total expenses for a given YYYY-MM month."""
    total = 0.0
    for record in get_expenses_for_month(expense_list, month_text):
        total += float(record["amount"])
    return round(total, 2)


def check_budget_status(expense_list, budgets_dict, month_text):
    """Check whether spending in month_text exceeds its budget limit."""
    spent = calculate_monthly_total(expense_list, month_text)
    limit = get_monthly_budget(budgets_dict, month_text)

    if limit is None:
        return {
            "month": month_text,
            "limit": None,
            "spent": spent,
            "remaining": None,
            "is_exceeded": False,
            "exceeded_by": 0.0,
            "status_text": "No Limit Set",
        }

    remaining = round(limit - spent, 2)
    is_exceeded = spent > limit
    exceeded_by = round(spent - limit, 2) if is_exceeded else 0.0
    status_text = "Budget Exceeded" if is_exceeded else "Within Budget"

    return {
        "month": month_text,
        "limit": round(limit, 2),
        "spent": spent,
        "remaining": remaining,
        "is_exceeded": is_exceeded,
        "exceeded_by": exceeded_by,
        "status_text": status_text,
    }


def get_exceeded_months(expense_list, budgets_dict):
    """Return a list of status dictionaries for all months exceeding their budget."""
    exceeded = []
    for month_key in sorted(budgets_dict.keys()):
        status = check_budget_status(expense_list, budgets_dict, month_key)
        if status["is_exceeded"]:
            exceeded.append(status)
    return exceeded


def get_exceeded_expense_ids(expense_list, budgets_dict):
    """Return a set of Expense IDs belonging to any month that exceeded its budget."""
    exceeded_months = set()
    for status in get_exceeded_months(expense_list, budgets_dict):
        exceeded_months.add(status["month"])

    flagged_ids = set()
    for record in expense_list:
        month_key = record["date"][:7]
        if month_key in exceeded_months:
            flagged_ids.add(record["expense_id"])
    return flagged_ids
