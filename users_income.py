"""
users_income.py - User registration, active user switching, and income logic.

Contains plain, beginner-friendly functions operating on lists and dictionaries.
"""

from datetime import datetime


def is_valid_date(date_text):
    """Return True if date_text matches YYYY-MM-DD and is a real calendar date."""
    text = str(date_text).strip()
    if len(text) != 10:
        return False
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_valid_month(month_text):
    """Return True if month_text matches YYYY-MM and is a valid month."""
    text = str(month_text).strip()
    if len(text) != 7:
        return False
    try:
        datetime.strptime(text, "%Y-%m")
        return True
    except ValueError:
        return False


def parse_positive_amount(amount_text):
    """Convert amount_text into a positive float. Returns (ok, value_or_error)."""
    text = str(amount_text).strip().replace(",", "")
    if not text:
        return False, "Amount cannot be empty."
    try:
        amount = float(text)
    except ValueError:
        return False, "Amount must be a valid number."
    if amount <= 0:
        return False, "Amount must be greater than zero."
    return True, round(amount, 2)


def is_valid_contact(contact_text):
    """Check that contact number contains 7 to 15 digits (spaces, +, - allowed)."""
    allowed_chars = "0123456789+- ()"
    cleaned = str(contact_text).strip()
    if not cleaned:
        return False
    for ch in cleaned:
        if ch not in allowed_chars:
            return False
    digits = ""
    for ch in cleaned:
        if ch.isdigit():
            digits += ch
    return 7 <= len(digits) <= 15


# ---------------------------------------------------------------------------
# User Management Functions
# ---------------------------------------------------------------------------

def find_user_index(users_list, user_id):
    """Return index of user matching user_id (case-insensitive), or -1."""
    target = str(user_id).strip().lower()
    for index, user in enumerate(users_list):
        if user["user_id"].strip().lower() == target:
            return index
    return -1


def get_active_user(users_list, active_user_id):
    """Return the active user dictionary, or None if not found."""
    index = find_user_index(users_list, active_user_id)
    if index >= 0:
        return users_list[index]
    return None


def register_user(users_list, user_id, name, contact):
    """Validate and add a new user to users_list. Returns (ok, message)."""
    clean_id = str(user_id).strip()
    clean_name = str(name).strip()
    clean_contact = str(contact).strip()

    if not clean_id:
        return False, "User ID cannot be empty."
    if not clean_name:
        return False, "Name cannot be empty."
    if not is_valid_contact(clean_contact):
        return False, "Contact number must contain 7 to 15 digits."
    if find_user_index(users_list, clean_id) >= 0:
        return False, f"User ID '{clean_id}' is already registered."

    users_list.append({
        "user_id": clean_id,
        "name": clean_name,
        "contact": clean_contact,
    })
    return True, f"Registered user '{clean_name}' ({clean_id})."


def switch_active_user(users_list, user_id):
    """Validate that user_id exists and return (ok, message, active_user_id)."""
    index = find_user_index(users_list, user_id)
    if index < 0:
        return False, f"User ID '{user_id}' was not found.", ""
    chosen = users_list[index]
    return True, f"Switched active user to {chosen['name']} ({chosen['user_id']}).", chosen["user_id"]


# ---------------------------------------------------------------------------
# Income Management Functions
# ---------------------------------------------------------------------------

def find_income_index(income_list, income_id):
    """Return index of income record matching income_id (case-insensitive), or -1."""
    target = str(income_id).strip().lower()
    for index, record in enumerate(income_list):
        if record["income_id"].strip().lower() == target:
            return index
    return -1


def add_income(income_list, income_id, source, date_text, amount_text):
    """Validate and append a new income record. Returns (ok, message)."""
    clean_id = str(income_id).strip()
    clean_source = str(source).strip()
    clean_date = str(date_text).strip()

    if not clean_id:
        return False, "Income ID cannot be empty."
    if find_income_index(income_list, clean_id) >= 0:
        return False, f"Income ID '{clean_id}' already exists."
    if not clean_source:
        return False, "Income source cannot be empty."
    if not is_valid_date(clean_date):
        return False, "Date must be in YYYY-MM-DD format (for example, 2026-12-23)."

    ok, result = parse_positive_amount(amount_text)
    if not ok:
        return False, result

    income_list.append({
        "income_id": clean_id,
        "source": clean_source,
        "date": clean_date,
        "amount": result,
    })
    return True, f"Added income record '{clean_id}' (Rs. {result:,.2f})."


def update_income(income_list, income_id, source, date_text, amount_text):
    """Update an existing income record found by Income ID. Returns (ok, message)."""
    clean_id = str(income_id).strip()
    index = find_income_index(income_list, clean_id)
    if index < 0:
        return False, f"Income ID '{clean_id}' not found."

    clean_source = str(source).strip()
    clean_date = str(date_text).strip()
    if not clean_source:
        return False, "Income source cannot be empty."
    if not is_valid_date(clean_date):
        return False, "Date must be in YYYY-MM-DD format (for example, 2026-12-23)."

    ok, result = parse_positive_amount(amount_text)
    if not ok:
        return False, result

    income_list[index]["source"] = clean_source
    income_list[index]["date"] = clean_date
    income_list[index]["amount"] = result
    return True, f"Updated income record '{income_list[index]['income_id']}'."


def delete_income(income_list, income_id):
    """Delete an income record by Income ID. Returns (ok, message)."""
    clean_id = str(income_id).strip()
    index = find_income_index(income_list, clean_id)
    if index < 0:
        return False, f"Income ID '{clean_id}' not found."
    removed = income_list.pop(index)
    return True, f"Deleted income record '{removed['income_id']}'."


def get_income_for_month(income_list, month_text):
    """Return a list of income records belonging to month_text (YYYY-MM)."""
    target = str(month_text).strip()
    matching = []
    for record in income_list:
        if record["date"].startswith(target):
            matching.append(record)
    return matching


def calculate_total_income(income_list, month=None):
    """Calculate total income across all records, or for a specific YYYY-MM month."""
    records = get_income_for_month(income_list, month) if month else income_list
    total = 0.0
    for record in records:
        total += float(record["amount"])
    return round(total, 2)


def calculate_source_wise_income(income_list, month=None):
    """Return a dictionary of {source: total_amount}, sorted highest first."""
    records = get_income_for_month(income_list, month) if month else income_list
    totals = {}
    for record in records:
        source = record["source"]
        if source not in totals:
            totals[source] = 0.0
        totals[source] += float(record["amount"])

    # Sort sources from highest total to lowest total
    sorted_pairs = sorted(totals.items(), key=lambda pair: pair[1], reverse=True)
    result = {}
    for source, amount in sorted_pairs:
        result[source] = round(amount, 2)
    return result
