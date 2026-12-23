# BudgetBuddy — Simple Code Explanation

This guide explains **your exact [budget_buddy.py](file:///h:/shreyas/GRIND/PYTHON/hackathon-sem1/budget_buddy.py)** in plain everyday English so you can quickly understand every part and answer viva questions confidently.

## How to Run
```powershell
python budget_buddy.py
```
No external libraries are needed—only Python's built-in `csv`, `json`, and `os` modules.

---

## 1. How Data Is Stored in Memory (Linked to Active User)

Every income entry, expense entry, and monthly budget is linked to the **active user's ID** (`active_user`):

- **`active_user`** (string or `None`):
  ```python
  active_user = "U1"
  ```
- **`users`** (list of dictionaries):
  ```python
  [{"id": "U1", "name": "Shreyas", "contact": "9876543210"}]
  ```
- **`income`** (list of dictionaries, each tagged with `"user_id"`):
  ```python
  [{"user_id": "U1", "id": "I1", "source": "Salary", "date": "2026-12-01", "amount": 20000.0}]
  ```
- **`expenses`** (list of dictionaries, each tagged with `"user_id"`):
  ```python
  [{"user_id": "U1", "id": "E1", "category": "Food", "description": "Lunch", "date": "2026-12-02", "amount": 3000.0}]
  ```
- **`budgets`** (nested dictionary mapping `user_id -> {month: limit}`):
  ```python
  {"U1": {"2026-12": 10000.0}, "U2": {"2026-12": 5000.0}}
  ```

When you switch the active user, every display, search, update, delete, budget check, analytics result, and monthly report automatically filters to **only that user's records**.

---

## 2. Program Flow

```text
python budget_buddy.py
        |
        v
main() calls load_records()   <-- loads income.csv, expenses.json, users.json, budgets.json
        |
        v
while True menu loop (shows Active User, options 1 to 23)
   |-- 1..2   -> Register user (sets active) / Switch Active User
   |-- 3..7   -> Section A: Active user's Income management
   |-- 8..14  -> Section B: Active user's Expenses & Budget
   |-- 15..20 -> Section C: Active user's Financial Analytics
   |-- 21..22 -> Section D: Active user's Monthly Report & Save all data
   |-- 23     -> save_all_records() and break (Exit)
```

---

## 3. Function-by-Function Walkthrough

### Helper Functions
| Function | What it does |
|----------|--------------|
| `has_active_user()` | Checks that `active_user` is not `None`; prints a warning if no user is selected yet. |
| `get_active_user_details()` | Returns the active user's dictionary (`id`, `name`, `contact`) or `None`. |
| `get_user_income()` | Returns a list containing only income records where `i.get("user_id") == active_user`. |
| `get_user_expenses()` | Returns a list containing only expense records where `e.get("user_id") == active_user`. |

### Section A — User and Income Management
| Function | Menu | What it does |
|----------|------|--------------|
| `register_user()` | `1` | Adds a new user dictionary to `users` and automatically sets `active_user = uid`. |
| `switch_user()` | `2` | Prints all registered users (marking `[ACTIVE]`) and switches `active_user` by ID. |
| `add_income()` | `3` | Tags the new income record with `"user_id": active_user` and appends it to `income`. |
| `display_income()` | `4` | Prints only the active user's income records (via `get_user_income()`). |
| `update_income()` | `5` | Updates an income record only if it matches both `active_user` and `"id"`. |
| `total_income()` | `6` | Sums `i["amount"]` for the active user's income records only. |
| `source_wise_income()` | `7` | Groups the active user's income totals by source using `result.get(source, 0)`. |

### Section B — Expense Management
| Function | Menu | What it does |
|----------|------|--------------|
| `add_expense()` | `8` | Tags the new expense record with `"user_id": active_user` and appends it to `expenses`. |
| `display_expenses()` | `9` | Prints only the active user's expenses (via `get_user_expenses()`). |
| `search_expense()` | `10` | Case-insensitive search by `id` or `category` inside the active user's expenses. |
| `update_expense()` | `11` | Updates an expense only if it matches both `active_user` and `"id"`. |
| `delete_expense()` | `12` | Deletes an expense only if it matches both `active_user` and `"id"`. |
| `set_budget()` | `13` | Saves `budgets[active_user][month] = limit` using a `"YYYY-MM"` key. |
| `check_budget()` | `14` | Sums the active user's expenses matching `e["date"][:7] == month` and compares with `budgets[active_user][month]`. |

### Section C — Financial Analytics
| Function | Menu | What it does |
|----------|------|--------------|
| `top_3_categories()` | `15` | Groups the active user's expenses by category, sorts descending with `lambda x: x[1]`, and prints the top 3. |
| `total_monthly_expenses()` | `16` | Sums the active user's expenses matching `e["date"][:7] == month`. |
| `total_savings()` | `17` | `sum(income) - sum(expenses)` for the active user only. |
| `highest_expense()` | `18` | Checks `if not user_exp:` first, then finds the largest entry with `max(..., key=lambda e: e["amount"])`. |
| `average_daily_expenses()` | `19` | Checks `if not user_exp:` first (prevents division by zero), groups by date, and computes `sum(daily.values()) / len(daily)`. |
| `compare_income_expenses()` | `20` | Compares the active user's total income and total expenses and prints savings. |

### Section D — Reports and Data Management
| Function | Menu | What it does |
|----------|------|--------------|
| `save_income()` | (via `22`/`23`) | Writes all users' income to `income.csv` using `csv.DictWriter` with headers `user_id,id,source,date,amount`. |
| `save_expenses()` | (via `22`/`23`) | Writes all users' expenses to `expenses.json` using `json.dump(..., indent=4)`. |
| `load_records()` | (startup) | Checks `os.path.exists(...)` for all 4 files, loads `active_user` + `users` from `users.json` (backward-compatible with old list format), and converts CSV `amount` strings back to `float`. |
| `save_all_records()` | `22`, `23` | Saves `income.csv`, `expenses.json`, `users.json` (`{"active_user": ..., "users": [...]}`), and `budgets.json`. |
| `generate_monthly_report()` | `21` | Builds and saves `monthly_report.txt` containing the active user's ID/name/contact, monthly income, expenses, savings, limit, and budget status. |

---

## 4. Key Python Concepts Used

- **`user_id` foreign-key linking**: Storing `"user_id": active_user` on every income/expense record works just like a database foreign key, letting multiple users share one CSV/JSON file without mixing up their data.
- **Nested dictionaries (`budgets[active_user][month]`)**: Lets every user have their own separate spending limit for the same month (for example, `U1` can set `10000` while `U2` sets `5000` for `2026-12`).
- **`result.get(key, 0)`**: Looks up a key in a dictionary; if missing, returns `0` instead of crashing with `KeyError`.
- **`date[:7]`**: String slicing that takes the first 7 characters of `"2026-12-23"` to get `"2026-12"` for monthly filtering.
- **`lambda x: x[1]` / `lambda e: e["amount"]`**: Short anonymous functions telling `sorted()` or `max()` which value to compare.
- **`global income, expenses, budgets, users, active_user`**: Tells Python to update the shared module-level variables inside `load_records()`, `register_user()`, and `switch_user()`.
- **`with open(...) as f:`**: Automatically closes the file after reading or writing.
- **`csv.DictWriter` / `csv.DictReader`**: Convert between Python dictionaries and CSV rows; CSV stores values as text, so `float(i["amount"])` converts amounts back to numbers.
- **`json.dump` / `json.load`**: Save and reload Python lists and dictionaries directly with numbers preserved.
- **`os.path.exists(...)`**: Prevents `FileNotFoundError` crashes on the first run before data files exist.

---

## 5. Quick Viva Questions & Answers

**Q1. How are income and expenses kept separate for different users?**
Every income and expense dictionary stores `"user_id": active_user`, and helper functions `get_user_income()` and `get_user_expenses()` filter records to match only the active user.

**Q2. Can one user accidentally update or delete another user's record?**
No—`update_income()`, `update_expense()`, and `delete_expense()` check both `record.get("user_id") == active_user` and `record["id"] == target_id`.

**Q3. How are monthly budgets separated per user?**
`budgets` is a nested dictionary structured as `{"U1": {"2026-12": 10000.0}}`, so each user has independent limits for every month.

**Q4. Why do we persist `active_user` inside `users.json`?**
So when the program restarts and calls `load_records()`, the last active user is remembered automatically.

**Q5. Why do we use `float(i["amount"])` after `csv.DictReader`?**
CSV files store every value as plain text strings, so amounts must be converted back to `float` before doing math.

**Q6. Why do `highest_expense()` and `average_daily_expenses()` check `if not user_exp:`?**
Calling `max()` on an empty list raises `ValueError`, and dividing by `len(daily)` when empty raises `ZeroDivisionError`.

---

## 6. Known Limitations (Good to Mention If Asked)
- Typing letters at `float(input(...))` raises `ValueError` (can be improved with `try/except ValueError`).
- Duplicate IDs and invalid date formats (`DD-MM-YYYY` instead of `YYYY-MM-DD`) are not rejected yet.
- `update_income()`, `update_expense()`, and `delete_expense()` match IDs case-sensitively (unlike `search_expense()` which uses `.lower()`).
