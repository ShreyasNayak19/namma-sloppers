# BudgetBuddy — Complete Code Explanation

This guide explains [budget_buddy.py](file:///h:/shreyas/GRIND/PYTHON/hackathon-sem1/budget_buddy.py) (the **two-way user-linked** version) in plain everyday English so you can walk an invigilator through every part with confidence.

## How to Run
```powershell
python budget_buddy.py
```
Uses only Python's built-in `csv`, `json`, and `os` modules.

---

## 1. How Data Is Linked & Stored in Memory

This version uses **two-way linking** between users and their records:

```text
users[]                               income[] / expenses[]
+-------------------------------+     +---------------------------------+
| id: "U1"                      | <-> | id: "I1", user_id: "U1", ...    |
| name: "Aarav"                 |     | id: "E1", user_id: "U1", ...    |
| contact: "9876543210"         |     +---------------------------------+
| income_ids: ["I1"]            |
| expense_ids: ["E1"]           |     budgets{}
+-------------------------------+     +---------------------------------+
                                      | ("U1", "2026-12"): 10000.0      |
active_user_id = "U1"                 +---------------------------------+
```

- **Forward link:** Each user dictionary tracks `"income_ids"` and `"expense_ids"`.
- **Reverse link:** Each income/expense record stores `"user_id"`.
- **`sync_user_links()`** rebuilds every user's `income_ids` and `expense_ids` directly from `income` and `expenses` on load, delete, and save so the two sides never go out of sync.
- **Tuple-keyed `budgets`:** Uses `(user_id, "YYYY-MM")` keys in memory; `save_budgets()` converts them into nested JSON (`{"U1": {"2026-12": 10000.0}}`) because JSON keys must be strings.

---

## 2. Program Flow (`actions` Dispatch Dictionary)

```text
python budget_buddy.py
        |
        v
load_records() -> reads income.csv, expenses.json, users.json, budgets.json
               -> calls sync_user_links() & picks first user if active_user_id is None
        |
        v
while True menu (shows Active User, options 1 to 25)
   |-- choice == "25" -> save_all_records() and break (Exit)
   |-- actions.get(choice) -> calls the matching function directly
   |-- otherwise -> prints "Invalid choice!"
```

Using the **`actions` dictionary** (`"1": register_user`, `"2": switch_user`, ...) replaces a long 24-branch `if/elif` chain with a single clean lookup.

---

## 3. Complete Function Walkthrough

### User & Linking Helpers
| Function | Menu | What it does |
|----------|------|--------------|
| `get_user(uid)` | helper | Finds and returns the user dictionary matching `uid`, or `None`. |
| `ensure_active_user()` | helper | Confirms `active_user_id` is valid; prompts `switch_user()` if missing or warns if no users exist. |
| `switch_user()` | `2` | Prints all users with their linked income/expense counts and switches `active_user_id`. |
| `sync_user_links()` | helper | Clears and rebuilds every user's `income_ids` and `expense_ids` from `income` and `expenses`. |
| `register_user()` | `1` | Rejects duplicate IDs, creates a user with empty ID lists, and sets them as active. |
| `view_user_ledger()` | `3` | Shows the active user's contact, linked IDs, total income, total expenses, and budgets. |

### Section A — Income Management
| Function | Menu | What it does |
|----------|------|--------------|
| `add_income()` | `4` | Rejects duplicate IDs globally, tags the record with `"user_id": uid`, and appends `iid` to `income_ids`. |
| `display_income()` | `5` | Lists only the active user's income records (prints a message if none). |
| `update_income()` | `6` | Updates an income record only if both `id` and `user_id` match the active user. |
| `delete_income()` | `7` | Removes the record safely (iterating `list(income)`) and calls `sync_user_links()`. |
| `total_income()` | `8` | Sums `i["amount"]` for the active user only. |
| `source_wise_income()` | `9` | Groups the active user's income totals by source with `result.get(source, 0)`. |

### Section B — Expense & Budget Management
| Function | Menu | What it does |
|----------|------|--------------|
| `add_expense()` | `10` | Rejects duplicate IDs globally, tags with `"user_id": uid`, and appends `eid` to `expense_ids`. |
| `display_expenses()` | `11` | Lists only the active user's expenses (prints a message if none). |
| `search_expense()` | `12` | Case-insensitive search by `id` or `category` inside the active user's expenses. |
| `update_expense()` | `13` | Updates an expense only if both `id` and `user_id` match the active user. |
| `delete_expense()` | `14` | Removes the expense safely (iterating `list(expenses)`) and calls `sync_user_links()`. |
| `set_budget()` | `15` | Stores `budgets[(uid, month)] = limit`. |
| `check_budget()` | `16` | Sums active user's expenses for `e["date"][:7] == month` and checks against `budgets[(uid, month)]`. |

### Section C — Financial Analytics
| Function | Menu | What it does |
|----------|------|--------------|
| `top_3_categories()` | `17` | Groups active user's expenses by category, sorts descending with `lambda x: x[1]`, and prints `[:3]`. |
| `total_monthly_expenses()` | `18` | Sums active user's expenses matching `e["date"][:7] == month`. |
| `total_savings()` | `19` | Computes `total_in - total_out` for the active user. |
| `highest_expense()` | `20` | Guards empty list, then uses `max(user_expenses, key=lambda e: e["amount"])`. |
| `average_daily_expenses()` | `21` | Groups by date, guards empty `daily` dict (no division by zero), prints `sum / len`. |
| `compare_income_expenses()` | `22` | Prints totals, whether income or expenses are greater, and net savings. |

### Section D — Reports & Data Persistence
| Function | Menu | What it does |
|----------|------|--------------|
| `save_income()` | (via `24`/`25`) | Writes `income.csv` with headers `id,user_id,source,date,amount` (`newline=""`). |
| `save_expenses()` | (via `24`/`25`) | Writes `expenses.json` using `json.dump(..., indent=4)`. |
| `save_budgets()` | (via `24`/`25`) | Converts tuple keys `(uid, month)` into nested JSON `{uid: {month: limit}}`. |
| `load_records()` | (startup) | Loads all 4 files (handles legacy `{month: limit}` budgets), converts CSV amounts to `float`, runs `sync_user_links()`, and sets `active_user_id` to `users[0]["id"]`. |
| `save_all_records()` | `24`, `25` | Calls `sync_user_links()`, then saves `income.csv`, `expenses.json`, `users.json`, and `budgets.json`. |
| `generate_monthly_report()` | `23` | Prints and saves a per-user report to `monthly_report_{uid}_{month}.txt` including linked Income/Expense IDs. |

### Standalone Linking Utilities (Bottom of File)
At the bottom of `budget_buddy.py` (after `if __name__ == "__main__": main()`), there are 3 extra helper utilities not currently wired into the menu:
- **`links`**: Dictionary holding `by_user`, `income_to_user`, and `expense_to_user` lookup maps.
- **`rebuild_links(users, income, expenses)`**: Rebuilds both forward and reverse lookup maps and syncs `users`.
- **`link_record_to_user(...)`**: Reassigns an existing income or expense ID to a different user (raising `ValueError` if either ID does not exist).
- **`get_user_bundle(user_id, users, income, expenses)`**: Returns a single dictionary bundling a user, their filtered records, and an `owner_lookup` map.

---

## 4. Key Files Created When You Run It
| File | Format | Contents |
|------|--------|----------|
| `income.csv` | CSV | All users' income (`id,user_id,source,date,amount`) |
| `expenses.json` | JSON | All users' expenses (list of dicts with `user_id`) |
| `users.json` | JSON | All users with `income_ids` and `expense_ids` |
| `budgets.json` | JSON | Nested `{user_id: {month: limit}}` |
| `monthly_report_<uid>_<month>.txt` | Text | Formatted report for that specific user and month |

---

## 5. Quick Viva Q&A

**Q1. Why convert `budgets` to a nested dictionary inside `save_budgets()`?**
In memory we use tuple keys like `("U1", "2026-12")`, which JSON does not allow as object keys. Converting to `{"U1": {"2026-12": 10000.0}}` makes it valid, readable JSON.

**Q2. Why does `delete_income()` loop over `list(income)` instead of `income`?**
Removing an element from a list while iterating directly over it can skip items; looping over a shallow copy (`list(income)`) prevents that bug.

**Q3. What does `sync_user_links()` guarantee?**
It rebuilds every user's `income_ids` and `expense_ids` from the actual `income` and `expenses` records so there are never stale, missing, or duplicate linked IDs after loading or deleting.

**Q4. Why use an `actions` dictionary in `main()`?**
Mapping menu strings (`"1"`–`"24"`) straight to function objects keeps the menu loop short and readable with `actions.get(choice)`.

**Q5. How does `load_records()` handle an old `budgets.json` file?**
If a value is a `dict`, it loads it as `{user_id: {month: limit}}`. Otherwise, it falls back to `("", month)` so old `{month: limit}` files still load without crashing.
