# BudgetBuddy — Simple Code Explanation

This guide explains **your exact [budget_buddy.py](file:///h:/shreyas/GRIND/PYTHON/hackathon-sem1/budget_buddy.py)** in plain everyday English so you can quickly understand every part and answer viva questions confidently.

## How to Run
```powershell
python budget_buddy.py
```
No external libraries are needed—only Python's built-in `csv`, `json`, and `os` modules.

---

## 1. How Data Is Stored in Memory

The program keeps four shared variables at the module level:

- **`users`** (list of dictionaries):
  ```python
  [{"id": "U1", "name": "Shreyas", "contact": "9876543210"}]
  ```
- **`income`** (list of dictionaries):
  ```python
  [{"id": "I1", "source": "Salary", "date": "2026-12-01", "amount": 20000.0}]
  ```
- **`expenses`** (list of dictionaries):
  ```python
  [{"id": "E1", "category": "Food", "description": "Lunch", "date": "2026-12-02", "amount": 3000.0}]
  ```
- **`budgets`** (single dictionary mapping month -> limit):
  ```python
  {"2026-12": 10000.0}
  ```

---

## 2. Program Flow

```text
python budget_buddy.py
        |
        v
main() calls load_records()   <-- loads income.csv, expenses.json, users.json, budgets.json
        |
        v
while True menu loop (options 1 to 22)
   |-- 1..6   -> Section A: Users & Income
   |-- 7..13  -> Section B: Expenses & Budget
   |-- 14..19 -> Section C: Financial Analytics
   |-- 20..21 -> Section D: Monthly Report & Save
   |-- 22     -> save_all_records() and break (Exit)
```

---

## 3. Function-by-Function Walkthrough

### Section A — User and Income Management
| Function | Menu | What it does |
|----------|------|--------------|
| `register_user()` | `1` | Takes `uid`, `name`, `contact` and appends a dictionary to `users`. |
| `add_income()` | `2` | Takes `iid`, `source`, `date`, `amount` (converted with `float()`), and appends to `income`. |
| `display_income()` | `3` | Loops through `income` and prints each dictionary. |
| `update_income()` | `4` | Searches `income` by `"id"`; updates `source`, `date`, `amount` and returns early when found. |
| `total_income()` | `5` | Uses a `for` loop to add up every `i["amount"]` in `income`. |
| `source_wise_income()` | `6` | Uses `result.get(source, 0) + i["amount"]` to group income totals by each source. |

### Section B — Expense Management
| Function | Menu | What it does |
|----------|------|--------------|
| `add_expense()` | `7` | Takes `eid`, `category`, `description`, `date`, `amount` and appends to `expenses`. |
| `display_expenses()` | `8` | Loops through `expenses` and prints each dictionary. |
| `search_expense()` | `9` | Converts input to lowercase (`.lower()`) and prints every expense whose `id` or `category` matches. |
| `update_expense()` | `10` | Finds an expense by `"id"` and overwrites `category`, `description`, `date`, and `amount`. |
| `delete_expense()` | `11` | Finds an expense by `"id"` and removes it with `expenses.remove(e)`. |
| `set_budget()` | `12` | Saves `budgets[month] = limit` using a `"YYYY-MM"` key. |
| `check_budget()` | `13` | Sums expenses matching `e["date"][:7] == month` and warns if `total > budgets[month]`. |

### Section C — Financial Analytics
| Function | Menu | What it does |
|----------|------|--------------|
| `top_3_categories()` | `14` | Groups totals by category, sorts descending with `sorted(..., key=lambda x: x[1], reverse=True)`, and prints the first 3 (`[:3]`). |
| `total_monthly_expenses()` | `15` | Sums `e["amount"]` for all expenses where `e["date"][:7] == month`. |
| `total_savings()` | `16` | Uses `sum(i["amount"] for i in income) - sum(e["amount"] for e in expenses)`. |
| `highest_expense()` | `17` | Checks `if not expenses:` first, then finds the largest entry with `max(expenses, key=lambda e: e["amount"])`. |
| `average_daily_expenses()` | `18` | Checks `if not expenses:` first (prevents division by zero), groups totals by date, and computes `sum(daily.values()) / len(daily)`. |
| `compare_income_expenses()` | `19` | Prints total income, total expenses, which one is greater (or equal), and net savings. |

### Section D — Reports and Data Management
| Function | Menu | What it does |
|----------|------|--------------|
| `save_income()` | (via `21`/`22`) | Writes `income` to `income.csv` using `csv.DictWriter` with headers `id,source,date,amount`. |
| `save_expenses()` | (via `21`/`22`) | Writes `expenses` to `expenses.json` using `json.dump(..., indent=4)`. |
| `load_records()` | (startup) | Checks `os.path.exists(...)` for all 4 files, loads them into global variables, and converts CSV `amount` strings back to `float`. |
| `save_all_records()` | `21`, `22` | Calls `save_income()`, `save_expenses()`, and writes `users.json` and `budgets.json`. |
| `generate_monthly_report()` | `20` | Calculates monthly income, expenses, savings, and budget status, prints the report, and writes it to `monthly_report.txt`. |

---

## 4. Key Python Concepts Used

- **`result.get(key, 0)`**: Looks up a key in a dictionary; if the key doesn't exist yet, returns `0` instead of crashing with `KeyError`.
- **`date[:7]`**: String slicing that takes the first 7 characters of `"2026-12-23"` to get `"2026-12"` for monthly filtering.
- **`lambda x: x[1]` / `lambda e: e["amount"]`**: Short anonymous functions telling `sorted()` or `max()` *which* value to compare.
- **`global income, expenses, budgets, users`**: Inside `load_records()`, tells Python to replace the outer shared variables instead of creating temporary local copies.
- **`with open(...) as f:`**: Automatically closes the file after reading or writing.
- **`csv.DictWriter` / `csv.DictReader`**: Convert between Python dictionaries and CSV rows; CSV stores everything as text, so `float(i["amount"])` converts amounts back to numbers.
- **`json.dump` / `json.load`**: Save and reload Python lists/dictionaries directly with numbers preserved (`indent=4` makes it easy to read).
- **`os.path.exists(...)`**: Checks whether a file already exists so the program doesn't crash with `FileNotFoundError` on the first run.
- **`if __name__ == "__main__":`**: Runs `main()` only when you execute `python budget_buddy.py` directly.

---

## 5. Quick Viva Questions & Answers

**Q1. Why do we use `float(i["amount"])` after `csv.DictReader`?**
CSV files store every value as plain text strings, so `"20000.0"` must be converted back to a `float` before doing math.

**Q2. Why does `save_income()` pass `newline=""` to `open()`?**
On Windows, it prevents `csv.DictWriter` from inserting extra blank lines between every CSV row.

**Q3. Why use `os.path.exists()` inside `load_records()`?**
On the first run, files like `income.csv` and `expenses.json` don't exist yet—checking first avoids a `FileNotFoundError` crash.

**Q4. Why do `highest_expense()` and `average_daily_expenses()` check `if not expenses:`?**
Calling `max()` on an empty list raises `ValueError`, and dividing by `len(daily)` when empty raises `ZeroDivisionError`.

**Q5. How does `budgets` work with months?**
It maps each `"YYYY-MM"` string to its limit (e.g., `{"2026-12": 10000.0}`), and `e["date"][:7]` extracts the month from every expense to compare against that limit.

**Q6. Why are `global` variables declared in `load_records()`?**
Without `global`, assigning `income = ...` inside the function would only create a local variable and leave the main `income` list empty.

---

## 6. Known Limitations (Good to Mention If Asked)
- Typing letters at `float(input(...))` raises `ValueError` (can be improved by wrapping numeric input in `try/except ValueError`).
- Duplicate IDs and invalid date formats (`DD-MM-YYYY` instead of `YYYY-MM-DD`) are not rejected yet.
- Empty lists or failed searches print nothing rather than a `"No records found"` message.
- `limit == 0` in `generate_monthly_report()` is treated the same as `"Budget not set"`.
