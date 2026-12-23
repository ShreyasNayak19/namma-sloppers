# =============================================================================
#  BUDGETBUDDY - PERSONAL FINANCE & EXPENSE TRACKING SYSTEM
#  Two-way user-linked version with clear comments for every small part.
# =============================================================================

# Built-in module for reading/writing CSV files (income.csv)
import csv
# Built-in module for reading/writing JSON files (expenses, users, budgets)
import json
# Built-in module for checking whether saved files exist on disk
import os

# ================= GLOBAL DATA COLLECTIONS =================

# List of user dictionaries: each has id, name, contact, income_ids, expense_ids
users = []
# List of income record dictionaries: each links to a user via "user_id"
income = []
# List of expense record dictionaries: each links to a user via "user_id"
expenses = []
# Dictionary mapping a (user_id, "YYYY-MM") tuple key to a budget limit float
budgets = {}  # {(user_id, "YYYY-MM"): limit}
# Stores the currently selected user's ID (or None if no user is active yet)
active_user_id = None


# ================= USER & LINKING HELPERS =================

# Find and return a user dictionary by User ID (returns None if not found)
def get_user(uid):
    # Loop through all registered users
    for u in users:
        # Check if this user's ID matches the target ID
        if u["id"] == uid:
            return u
    # Return None if no matching user exists
    return None


# Make sure an active user is selected before running user-specific actions
def ensure_active_user(prompt_if_missing=True):
    global active_user_id
    # If active_user_id is set and still exists in users, reuse it
    if active_user_id and get_user(active_user_id):
        return active_user_id

    # If no users have been registered yet, tell the user and return None
    if not users:
        print("No users registered yet. Please register a user first.")
        return None

    # Allow callers to skip prompting if they only want a silent check
    if not prompt_if_missing:
        return None

    # Otherwise, ask the user to choose an active user from the list
    return switch_user()


# Display all registered users with linked record counts and switch active user
def switch_user():
    global active_user_id
    # Stop early if the users list is empty
    if not users:
        print("No users available.")
        return None

    # List every user along with how many income and expense IDs are linked
    print("\nRegistered Users:")
    for u in users:
        inc_count = len(u.get("income_ids", []))
        exp_count = len(u.get("expense_ids", []))
        print(f"  - {u['id']}: {u['name']} ({inc_count} income, {exp_count} expenses)")

    # Ask which User ID should become active and strip extra spaces
    uid = input("Enter User ID to set as active: ").strip()
    # Update active_user_id if that user exists
    if get_user(uid):
        active_user_id = uid
        print(f"Active user set to {uid}.")
        return active_user_id

    # Warn if no user matched the entered ID
    print("User not found!")
    return None


# Rebuild every user's income_ids and expense_ids lists from actual records
def sync_user_links():
    """Rebuild each user's income_ids and expense_ids from actual records."""
    # Temporary lookup dictionary {user_id: user_dict} for fast access
    user_map = {}
    for u in users:
        # Ensure both ID-list keys exist on every user (useful for old files)
        u.setdefault("income_ids", [])
        u.setdefault("expense_ids", [])
        # Clear old IDs so we rebuild a clean, duplicate-free list
        u["income_ids"].clear()
        u["expense_ids"].clear()
        user_map[u["id"]] = u

    # Re-link every income record ID back to its owning user
    for i in income:
        uid = i.get("user_id")
        if uid in user_map and i["id"] not in user_map[uid]["income_ids"]:
            user_map[uid]["income_ids"].append(i["id"])

    # Re-link every expense record ID back to its owning user
    for e in expenses:
        uid = e.get("user_id")
        if uid in user_map and e["id"] not in user_map[uid]["expense_ids"]:
            user_map[uid]["expense_ids"].append(e["id"])


# Register a new user, initialize their linked ID lists, and set them active
def register_user():
    global active_user_id
    # Read and trim the User ID
    uid = input("Enter User ID: ").strip()
    # Reject duplicate User IDs
    if get_user(uid):
        print("User ID already exists!")
        return

    # Read user name and contact number
    name = input("Enter Name: ").strip()
    contact = input("Enter Contact Number: ").strip()

    # Append the new user dictionary with empty income_ids and expense_ids lists
    users.append({
        "id": uid,
        "name": name,
        "contact": contact,
        "income_ids": [],
        "expense_ids": [],
    })
    # Immediately switch active_user_id to the newly registered user
    active_user_id = uid
    print(f"User registered successfully! Active user is now {uid}.")


# Show a combined summary (ledger) for the currently active user
def view_user_ledger():
    # Ensure we have an active user first
    uid = ensure_active_user()
    if not uid:
        return

    # Gather the user dict plus their filtered income, expenses, and budgets
    user = get_user(uid)
    user_income = [i for i in income if i.get("user_id") == uid]
    user_expenses = [e for e in expenses if e.get("user_id") == uid]
    user_budgets = {m: lim for (u_id, m), lim in budgets.items() if u_id == uid}

    # Print the user's contact, linked IDs, totals, and configured budgets
    print(f"\n--- Ledger for {user['name']} ({uid}) ---")
    print("Contact:", user["contact"])
    print("Linked Income IDs:", user.get("income_ids", []))
    print("Linked Expense IDs:", user.get("expense_ids", []))
    print(f"Total Income: {sum(i['amount'] for i in user_income)}")
    print(f"Total Expenses: {sum(e['amount'] for e in user_expenses)}")
    print("Budgets (YYYY-MM):", user_budgets)


# ================= SECTION A: INCOME MANAGEMENT =================

# Add a new income record and link it two-way with the active user
def add_income():
    # Ensure an active user exists to own this record
    uid = ensure_active_user()
    if not uid:
        return

    # Read Income ID and reject duplicates across all income records
    iid = input("Enter Income ID: ").strip()
    if any(i["id"] == iid for i in income):
        print("Income ID already exists!")
        return

    # Read source, date, and numeric amount
    source = input("Enter Income Source: ").strip()
    date = input("Enter Date (YYYY-MM-DD): ").strip()
    amount = float(input("Enter Amount: "))

    # Append the income record tagged with the active user's ID
    income.append({
        "id": iid,
        "user_id": uid,
        "source": source,
        "date": date,
        "amount": amount,
    })
    # Also add this income ID to the active user's income_ids list
    get_user(uid)["income_ids"].append(iid)
    print(f"Income {iid} added and linked to user {uid}!")


# Display all income records owned by the active user
def display_income():
    uid = ensure_active_user()
    if not uid:
        return

    # Filter income records matching the active user
    rows = [i for i in income if i.get("user_id") == uid]
    if not rows:
        print("No income records for this user.")
        return
    # Print each matching income dictionary
    for i in rows:
        print(i)


# Update an income record owned by the active user
def update_income():
    uid = ensure_active_user()
    if not uid:
        return

    # Ask which Income ID to modify
    iid = input("Enter Income ID: ").strip()
    for i in income:
        # Match both the Income ID and active user owner
        if i["id"] == iid and i.get("user_id") == uid:
            i["source"] = input("Enter new source: ").strip()
            i["date"] = input("Enter new date (YYYY-MM-DD): ").strip()
            i["amount"] = float(input("Enter new amount: "))
            print("Income updated!")
            return

    print("Income not found for active user!")


# Delete an income record owned by the active user and unlink its ID
def delete_income():
    uid = ensure_active_user()
    if not uid:
        return

    # Ask which Income ID to remove
    iid = input("Enter Income ID: ").strip()
    # Iterate over a shallow copy list(income) so removing inside loop is safe
    for i in list(income):
        if i["id"] == iid and i.get("user_id") == uid:
            income.remove(i)
            # Rebuild user income_ids/expense_ids lists after deletion
            sync_user_links()
            print("Income deleted and unlinked!")
            return

    print("Income not found for active user!")


# Calculate and print total income for the active user
def total_income():
    uid = ensure_active_user()
    if not uid:
        return

    # Sum amounts across only the active user's income records
    total = sum(i["amount"] for i in income if i.get("user_id") == uid)
    print(f"Total Income ({uid}):", total)


# Group and print the active user's income totals by source
def source_wise_income():
    uid = ensure_active_user()
    if not uid:
        return

    # Dictionary mapping {source: total_amount}
    result = {}
    for i in income:
        if i.get("user_id") == uid:
            source = i["source"]
            # Add amount to existing source total (default 0 if new)
            result[source] = result.get(source, 0) + i["amount"]

    # Print each source and its combined amount
    for source, amount in result.items():
        print(source, ":", amount)


# ================= SECTION B: EXPENSE & BUDGET MANAGEMENT =================

# Add a new expense record and link it two-way with the active user
def add_expense():
    uid = ensure_active_user()
    if not uid:
        return

    # Read Expense ID and reject duplicates across all expenses
    eid = input("Enter Expense ID: ").strip()
    if any(e["id"] == eid for e in expenses):
        print("Expense ID already exists!")
        return

    # Read category, description, date, and numeric amount
    category = input("Enter Category: ").strip()
    description = input("Enter Description: ").strip()
    date = input("Enter Date (YYYY-MM-DD): ").strip()
    amount = float(input("Enter Amount: "))

    # Append the expense record tagged with the active user's ID
    expenses.append({
        "id": eid,
        "user_id": uid,
        "category": category,
        "description": description,
        "date": date,
        "amount": amount,
    })
    # Also record this expense ID inside the active user's expense_ids list
    get_user(uid)["expense_ids"].append(eid)
    print(f"Expense {eid} added and linked to user {uid}!")


# Display all expenses belonging to the active user
def display_expenses():
    uid = ensure_active_user()
    if not uid:
        return

    # Filter expenses matching the active user
    rows = [e for e in expenses if e.get("user_id") == uid]
    if not rows:
        print("No expenses for this user.")
        return
    # Print each matching expense dictionary
    for e in rows:
        print(e)


# Search the active user's expenses by exact ID or Category (case-insensitive)
def search_expense():
    uid = ensure_active_user()
    if not uid:
        return

    # Normalize the search keyword to lowercase
    key = input("Enter Expense ID or Category: ").strip().lower()
    # Keep records belonging to active user whose ID or category matches
    matches = [
        e for e in expenses
        if e.get("user_id") == uid
        and (e["id"].lower() == key or e["category"].lower() == key)
    ]
    if not matches:
        print("No matching expenses found.")
        return
    for e in matches:
        print(e)


# Update an expense record belonging to the active user
def update_expense():
    uid = ensure_active_user()
    if not uid:
        return

    eid = input("Enter Expense ID: ").strip()
    for e in expenses:
        # Match both Expense ID and active user owner
        if e["id"] == eid and e.get("user_id") == uid:
            e["category"] = input("Enter new category: ").strip()
            e["description"] = input("Enter new description: ").strip()
            e["date"] = input("Enter new date (YYYY-MM-DD): ").strip()
            e["amount"] = float(input("Enter new amount: "))
            print("Expense updated!")
            return

    print("Expense not found for active user!")


# Delete an expense record owned by the active user and unlink its ID
def delete_expense():
    uid = ensure_active_user()
    if not uid:
        return

    eid = input("Enter Expense ID: ").strip()
    # Iterate over list(expenses) copy so removal during loop is safe
    for e in list(expenses):
        if e["id"] == eid and e.get("user_id") == uid:
            expenses.remove(e)
            # Keep user income_ids/expense_ids in sync after deletion
            sync_user_links()
            print("Expense deleted and unlinked!")
            return

    print("Expense not found for active user!")


# Set a monthly spending limit for the active user using tuple key (uid, month)
def set_budget():
    uid = ensure_active_user()
    if not uid:
        return

    month = input("Enter Month (YYYY-MM): ").strip()
    limit = float(input("Enter Monthly Budget: "))
    # Store limit under the composite key (user_id, "YYYY-MM")
    budgets[(uid, month)] = limit
    print(f"Budget set for {uid} in {month}!")


# Compare the active user's monthly spending against their saved budget limit
def check_budget():
    uid = ensure_active_user()
    if not uid:
        return

    month = input("Enter Month (YYYY-MM): ").strip()
    # Sum expenses for active user whose date starts with YYYY-MM ([:7])
    total = sum(
        e["amount"] for e in expenses
        if e.get("user_id") == uid and e["date"][:7] == month
    )
    key = (uid, month)
    if key in budgets:
        limit = budgets[key]
        print("Budget:", limit)
        print("Expenses:", total)
        print("WARNING! Budget exceeded!" if total > limit else "Within budget!")
    else:
        print("Budget not set for this user and month!")


# ================= SECTION C: FINANCIAL ANALYTICS =================

# Group and print the active user's top 3 spending categories
def top_3_categories():
    uid = ensure_active_user()
    if not uid:
        return

    # Build {category: total_spent} dictionary for the active user
    result = {}
    for e in expenses:
        if e.get("user_id") == uid:
            category = e["category"]
            result[category] = result.get(category, 0) + e["amount"]

    # Sort (category, total) pairs by total amount descending
    sorted_categories = sorted(result.items(), key=lambda x: x[1], reverse=True)
    print(f"Top 3 Spending Categories ({uid}):")
    # Print at most the top 3 categories
    for category, amount in sorted_categories[:3]:
        print(category, ":", amount)


# Calculate total monthly expenses for the active user
def total_monthly_expenses():
    uid = ensure_active_user()
    if not uid:
        return

    month = input("Enter Month (YYYY-MM): ").strip()
    # Sum active user's expenses matching the chosen YYYY-MM
    total = sum(
        e["amount"] for e in expenses
        if e.get("user_id") == uid and e["date"][:7] == month
    )
    print("Total Monthly Expenses:", total)


# Calculate total savings (income - expenses) for the active user
def total_savings():
    uid = ensure_active_user()
    if not uid:
        return

    total_in = sum(i["amount"] for i in income if i.get("user_id") == uid)
    total_out = sum(e["amount"] for e in expenses if e.get("user_id") == uid)
    print("Total Savings:", total_in - total_out)


# Find and display the single highest expense for the active user
def highest_expense():
    uid = ensure_active_user()
    if not uid:
        return

    user_expenses = [e for e in expenses if e.get("user_id") == uid]
    # Guard against calling max() on an empty list
    if not user_expenses:
        print("No expenses recorded for this user!")
        return

    # Pick the expense dictionary with the highest "amount"
    highest = max(user_expenses, key=lambda e: e["amount"])
    print("Highest Expense:")
    print(highest)


# Calculate average spending per unique day for the active user
def average_daily_expenses():
    uid = ensure_active_user()
    if not uid:
        return

    # Group total spending by date string {date: total}
    daily = {}
    for e in expenses:
        if e.get("user_id") == uid:
            date = e["date"]
            daily[date] = daily.get(date, 0) + e["amount"]

    # Guard against dividing by zero when the user has no expenses
    if not daily:
        print("No expenses recorded for this user!")
        return

    # Average = sum of daily totals / number of unique dates
    print("Average Daily Expenses:", sum(daily.values()) / len(daily))


# Compare total income and total expenses side-by-side for the active user
def compare_income_expenses():
    uid = ensure_active_user()
    if not uid:
        return

    total_in = sum(i["amount"] for i in income if i.get("user_id") == uid)
    total_out = sum(e["amount"] for e in expenses if e.get("user_id") == uid)

    print("Total Income:", total_in)
    print("Total Expenses:", total_out)
    if total_in > total_out:
        print("Income is greater than expenses.")
    elif total_out > total_in:
        print("Expenses are greater than income.")
    else:
        print("Income and expenses are equal.")
    print("Savings:", total_in - total_out)


# ================= SECTION D: REPORTS & DATA PERSISTENCE =================

# Save all income records to income.csv using DictWriter
def save_income():
    # newline="" prevents extra blank lines on Windows
    with open("income.csv", "w", newline="") as f:
        # Column headers matching the income dictionary keys
        fields = ["id", "user_id", "source", "date", "amount"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(income)
    print("Income saved in CSV!")


# Save all expense records to expenses.json with readable indentation
def save_expenses():
    with open("expenses.json", "w") as f:
        json.dump(expenses, f, indent=4)
    print("Expenses saved in JSON!")


# Save tuple-keyed budgets as nested JSON {user_id: {month: limit}}
# (JSON keys must be strings, so tuple keys cannot be dumped directly)
def save_budgets():
    nested = {}
    for (uid, month), limit in budgets.items():
        nested.setdefault(uid, {})[month] = limit
    with open("budgets.json", "w") as f:
        json.dump(nested, f, indent=4)


# Load previously saved CSV/JSON records and rebuild all user links
def load_records():
    global income, expenses, budgets, users, active_user_id

    # Load income.csv if present and convert text amounts back to float
    if os.path.exists("income.csv"):
        with open("income.csv", "r") as f:
            income = list(csv.DictReader(f))
            for i in income:
                i["amount"] = float(i["amount"])
                i["user_id"] = i.get("user_id") or ""

    # Load expenses.json if present
    if os.path.exists("expenses.json"):
        with open("expenses.json", "r") as f:
            expenses = json.load(f)

    # Load users.json if present (handles both list and legacy {"users": [...]} dict)
    if os.path.exists("users.json"):
        with open("users.json", "r") as f:
            raw_users = json.load(f)
            if isinstance(raw_users, dict):
                users = raw_users.get("users", [])
            else:
                users = raw_users

    # Load budgets.json and convert nested dicts back to (user_id, month) tuple keys
    budgets = {}
    if os.path.exists("budgets.json"):
        with open("budgets.json", "r") as f:
            raw_budgets = json.load(f)
            for key, val in raw_budgets.items():
                if isinstance(val, dict):
                    for month, limit in val.items():
                        budgets[(key, month)] = float(limit)
                else:
                    # Backward compatibility with old {month: limit} format
                    budgets[("", key)] = float(val)

    # Ensure every user's income_ids and expense_ids match loaded records
    sync_user_links()
    # Default active_user_id to the first loaded user if none is active yet
    if users and not active_user_id:
        active_user_id = users[0]["id"]
    print("Previous records loaded and linked!")


# Sync user link lists and save all four data files to disk
def save_all_records():
    sync_user_links()
    save_income()
    save_expenses()
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)
    save_budgets()


# Build, print, and save a per-user monthly report (.txt)
def generate_monthly_report():
    uid = ensure_active_user()
    if not uid:
        return

    user = get_user(uid)
    month = input("Enter Month (YYYY-MM): ").strip()

    # Filter income and expenses for the active user and chosen month
    month_income = [i for i in income if i.get("user_id") == uid and i["date"][:7] == month]
    month_expenses = [e for e in expenses if e.get("user_id") == uid and e["date"][:7] == month]

    # Compute totals, savings, and budget limit
    total_in = sum(i["amount"] for i in month_income)
    total_out = sum(e["amount"] for e in month_expenses)
    savings = total_in - total_out
    limit = budgets.get((uid, month), 0)

    # Determine budget status string
    if limit == 0:
        status = "Budget not set"
    elif total_out > limit:
        status = "Budget exceeded"
    else:
        status = "Within budget"

    # Format the multi-line text report
    report = f"""
    BUDGETBUDDY MONTHLY REPORT

    User: {user['name']} ({uid})
    Month: {month}
    Income IDs: {[i['id'] for i in month_income]}
    Expense IDs: {[e['id'] for e in month_expenses]}

    Total Income: {total_in}
    Total Expenses: {total_out}
    Total Savings: {savings}

    Monthly Budget: {limit}
    Budget Status: {status}
    """
    print(report)

    # Save the report under a unique filename per user and month
    filename = f"monthly_report_{uid}_{month}.txt"
    with open(filename, "w") as f:
        f.write(report)
    print(f"Monthly report generated: {filename}")


# ================= MAIN MENU LOOP =================

# Entry-point function: loads saved records and runs the 25-option CLI menu
def main():
    # Automatically load existing CSV/JSON files and rebuild links on startup
    load_records()

    # Dispatch dictionary mapping menu choice numbers to handler functions
    actions = {
        "1": register_user,
        "2": switch_user,
        "3": view_user_ledger,
        "4": add_income,
        "5": display_income,
        "6": update_income,
        "7": delete_income,
        "8": total_income,
        "9": source_wise_income,
        "10": add_expense,
        "11": display_expenses,
        "12": search_expense,
        "13": update_expense,
        "14": delete_expense,
        "15": set_budget,
        "16": check_budget,
        "17": top_3_categories,
        "18": total_monthly_expenses,
        "19": total_savings,
        "20": highest_expense,
        "21": average_daily_expenses,
        "22": compare_income_expenses,
        "23": generate_monthly_report,
        "24": save_all_records,
    }

    # Repeat the menu until the user selects 25 (Exit)
    while True:
        current_label = active_user_id or "None"
        print(f"\n===== BUDGETBUDDY (Active User: {current_label}) =====")
        print("1. Register User          2. Switch Active User     3. View User Ledger")
        print("4. Add Income             5. Display Income         6. Update Income")
        print("7. Delete Income          8. Total Income           9. Source-wise Income")
        print("10. Add Expense           11. Display Expenses      12. Search Expense")
        print("13. Update Expense        14. Delete Expense        15. Set Budget")
        print("16. Check Budget          17. Top 3 Categories      18. Monthly Expenses")
        print("19. Total Savings         20. Highest Expense       21. Avg Daily Expenses")
        print("22. Compare Inc/Exp       23. Monthly Report        24. Save Records")
        print("25. Exit")

        # Read the user's choice and handle Exit separately
        choice = input("Enter your choice: ").strip()
        if choice == "25":
            # Save all records before exiting the loop
            save_all_records()
            print("Thank you for using BudgetBuddy!")
            break
        # Look up the matching function and call it if valid
        handler = actions.get(choice)
        if handler:
            handler()
        else:
            print("Invalid choice!")


# Run main() only when executed directly (`python budget_buddy.py`)
if __name__ == "__main__":
    main()


# ================= STANDALONE LINKING HELPER UTILITIES =================
# Note: These helpers below are NOT currently called by main() or the menu.
# They provide reusable forward/reverse link indexes and record reassignment.

# In-memory index mapping users <-> income IDs <-> expense IDs
links = {
    "by_user": {},          # user_id -> {"income_ids": set(), "expense_ids": set()}
    "income_to_user": {},   # income_id -> user_id
    "expense_to_user": {},  # expense_id -> user_id
}


# Recompute forward (by_user) and reverse (*_to_user) link dictionaries
def rebuild_links(users, income, expenses):
    """Recompute all forward and reverse ID links from current records."""
    # Start fresh with empty ID lists for every registered user
    links["by_user"] = {
        u["id"]: {"income_ids": [], "expense_ids": []} for u in users
    }
    links["income_to_user"].clear()
    links["expense_to_user"].clear()

    # Populate forward and reverse maps for all income records
    for inc in income:
        iid = inc["id"]
        uid = inc.get("user_id")
        if uid in links["by_user"]:
            links["income_to_user"][iid] = uid
            if iid not in links["by_user"][uid]["income_ids"]:
                links["by_user"][uid]["income_ids"].append(iid)

    # Populate forward and reverse maps for all expense records
    for exp in expenses:
        eid = exp["id"]
        uid = exp.get("user_id")
        if uid in links["by_user"]:
            links["expense_to_user"][eid] = uid
            if eid not in links["by_user"][uid]["expense_ids"]:
                links["by_user"][uid]["expense_ids"].append(eid)

    # Mirror the rebuilt ID lists back onto each user dictionary
    for u in users:
        entry = links["by_user"].get(u["id"], {"income_ids": [], "expense_ids": []})
        u["income_ids"] = list(entry["income_ids"])
        u["expense_ids"] = list(entry["expense_ids"])


# Reassign/attach an existing income or expense record to another user ID
def link_record_to_user(record_type, record_id, target_user_id, users, income, expenses):
    """Move or attach an existing income/expense ID to a user ID."""
    # Verify the target user exists
    if not any(u["id"] == target_user_id for u in users):
        raise ValueError(f"User '{target_user_id}' does not exist.")

    # Pick the income or expenses list and look up the record by ID
    pool = income if record_type == "income" else expenses
    record = next((r for r in pool if r["id"] == record_id), None)
    if record is None:
        raise ValueError(f"{record_type.title()} ID '{record_id}' does not exist.")

    # Update the owner user_id and recompute all forward/reverse links
    record["user_id"] = target_user_id
    rebuild_links(users, income, expenses)


# Build a single combined dictionary containing a user's records and owner lookup
def get_user_bundle(user_id, users, income, expenses):
    """Return a single interconnected view for one user."""
    # Find the target user dictionary (return None if missing)
    user = next((u for u in users if u["id"] == user_id), None)
    if user is None:
        return None

    # Convert linked ID lists to sets for fast membership checks
    inc_ids = set(links["by_user"].get(user_id, {}).get("income_ids", []))
    exp_ids = set(links["by_user"].get(user_id, {}).get("expense_ids", []))

    # Return the user, filtered records, and reverse owner lookup map
    return {
        "user": user,
        "income": [i for i in income if i["id"] in inc_ids],
        "expenses": [e for e in expenses if e["id"] in exp_ids],
        "owner_lookup": {
            **{f"income:{k}": v for k, v in links["income_to_user"].items() if v == user_id},
            **{f"expense:{k}": v for k, v in links["expense_to_user"].items() if v == user_id},
        },
    }
