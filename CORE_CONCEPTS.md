# BudgetBuddy — Core Python Concepts Guide (Viva Prep)

This guide explains the core Python concepts used in `budget_buddy.py` in simple everyday words so you can walk an invigilator through every part of the program confidently.

---

## 1. How Data Is Stored in Memory

In `budget_buddy.py`, we store records as a **list of dictionaries**.
- The **list** holds multiple records in order (like rows in a table).
- Each **dictionary** holds one record using clear named keys (like columns in a table).

```text
income_list (a list)
  |
  +-- [0] {"income_id": "INC001", "source": "Salary",    "date": "2026-12-01", "amount": 25000.0}
  +-- [1] {"income_id": "INC002", "source": "Freelance", "date": "2026-12-08", "amount": 6000.0}

expense_list (a list)
  |
  +-- [0] {"expense_id": "EXP001", "category": "Rent", "description": "PG rent", "date": "2026-12-02", "amount": 9500.0}
  +-- [1] {"expense_id": "EXP002", "category": "Food", "description": "Meals",   "date": "2026-12-05", "amount": 4200.0}
```

Monthly budgets use a **single dictionary** mapping each month string to its spending limit:
```text
budgets_dict = {"2026-12": 22000.0, "2026-11": 20000.0}
```

Using dictionaries makes the code easy to read (`record["amount"]` instead of confusing index numbers like `record[3]`).

---

## 2. File Handling: `csv` vs. `json` vs. `.txt`

| File | Python Tool | How It Works | Why It Fits |
|------|-------------|--------------|-------------|
| `income.csv` | `csv.DictWriter` / `csv.DictReader` | Saves each dictionary as a comma-separated row with column headers at the top, and reads each row back as a dictionary. | Income is simple, flat, tabular data that opens nicely in Excel or Google Sheets. |
| `expenses.json` | `json.dump` / `json.load` | Converts a Python list/dictionary directly into indented JSON text (`indent=4`) and loads it right back with number types preserved. | Expenses have richer structured fields (like descriptions with commas) and JSON preserves numbers (`float`) automatically. |
| `budget_report.txt` | `open(path, "w")` | Writes a plain formatted text string line by line to a `.txt` file. | Best for human-readable reports that anyone can open, print, or email without special software. |

*(We also save `users.json` and `budgets.json` with `json.dump`/`json.load` so registered users and monthly spending limits persist between runs.)*

**Why use `with open(...) as file:`?**
It automatically closes the file when the block finishes, even if an error happens.

**Why convert `float(row["amount"])` when loading CSV?**
CSV files store everything as text strings (like `"25000.00"`), so we convert it back to a `float` before doing addition or subtraction.

---

## 3. Core Logic Walkthrough

### A. Grouping (Source-wise Income & Top 3 Spending Categories)
1. Start with an empty dictionary: `totals = {}`.
2. Loop through every record using a `for` loop.
3. If the source/category is not in `totals` yet, set it to `0.0`.
4. Add the record's amount to `totals[key]`.
5. Turn `totals` into a list of `(name, total)` pairs, call `pairs.sort(key=get_pair_amount, reverse=True)`, and take `pairs[:3]` for the top 3 categories.

### B. Searching (By Expense ID or Category)
1. Convert the search keyword to lowercase with `.lower()`.
2. Loop through every expense in `expense_list`.
3. Check if the keyword appears inside `record["expense_id"].lower()` **or** `record["category"].lower()` using the `in` operator.
4. Append every matching record to a `results` list and display it.

### C. Updating and Deleting (By ID)
- First call `find_income_index()` or `find_expense_index()`, which loops through the list and returns the matching position (or `-1` if not found).
- **Update:** Modify the dictionary values directly at `expense_list[index]`.
- **Delete:** Remove the item from the list using `expense_list.pop(index)`.
- Immediately save the updated list back to `income.csv` or `expenses.json`.

### D. Budget-Limit Checking
1. Sum all expenses whose `date` starts with the chosen month (e.g., `"2026-12"`).
2. Check if that month exists in `budgets_dict`.
3. Compare `spent > limit`:
   - If true, mark `is_exceeded = True`, calculate `spent - limit`, and flag every expense in that month with `OVER!`.
   - If false, calculate remaining budget `limit - spent`.

### E. Safe Average Daily Expense (No Division by Zero)
1. If there are no expense records (`len(records) == 0`), immediately return `(0.0, 0)`.
2. Otherwise, collect each unique `date` into a list (`if date not in unique_dates: unique_dates.append(date)`).
3. Divide total spending by `len(unique_dates)`.

---

## 4. Program Flow (`while True` Menu Loop)

```text
Start: python budget_buddy.py
        |
        v
load_all_data()  <-- reads income.csv, expenses.json, users.json, budgets.json
        |
        v
Main Menu Loop (while True)
  |-- 1 -> Section A sub-menu (Users & Income)       --> auto-saves users.json / income.csv
  |-- 2 -> Section B sub-menu (Expenses & Budgets)   --> auto-saves expenses.json / budgets.json
  |-- 3 -> Section C sub-menu (Analytics)            --> calculates totals, top 3, highest, avg
  |-- 4 -> Section D sub-menu (Reports & Data)       --> previews / saves budget_report.txt
  |-- 5 -> Load Sample Data (fast live demo)
  |-- 0 -> Save all data and `break` out of the loop (Exit)
```

Every invalid numeric input is wrapped in `try/except ValueError`, and every menu checks `if/elif/else`, so bad input shows a friendly message and loops back instead of crashing.

---

## 5. Invigilator Viva Q&A

**Q1. Why did you use both CSV and JSON instead of only one format?**
Income records are simple flat tables with fixed columns, so `csv.DictWriter` and `csv.DictReader` make them easy to view in Excel. Expense records and budgets store structured key-value data (including descriptions that may contain commas), and `json.dump`/`json.load` preserve data types cleanly.

**Q2. What happens if the user runs the program for the first time when no files exist yet?**
Every load function first checks `if not os.path.exists(file_path):` and returns an empty list (`[]`) or empty dictionary (`{}`). This prevents `FileNotFoundError` crashes on a fresh start.

**Q3. How do you prevent the program from crashing if someone types letters instead of a number?**
We use a `try/except ValueError` block inside `ask_positive_amount()`. If `float(input)` fails, it prints a friendly error message and asks again using a `while True` loop.

**Q4. How do you avoid a `ZeroDivisionError` when calculating average daily expenses?**
Before dividing, we check `if len(records) == 0:` and return `0.0, 0` immediately. We only divide by the number of unique expense dates when at least one record exists.

**Q5. How do you find the top 3 spending categories without using `lambda`?**
We sum each category inside a dictionary, convert it to a list of `(category, total)` pairs, and sort using a simple helper function `def get_pair_amount(pair): return pair[1]`. Then slicing `pairs[:3]` gives the top 3 categories.

**Q6. How does your budget alert detect overspending?**
`check_budget_status()` sums all expenses whose `date` begins with the target month (`YYYY-MM`) and compares that sum against `budgets_dict[month]`. Whenever `spent > limit`, the month is flagged and every expense from that month displays `OVER!` in the table.

**Q7. Why did you split the code into functions instead of writing everything inside `main()`?**
Each function handles one clear job (like `add_expense`, `search_expenses`, or `save_income_csv`), making the code easy to read, test, and debug. It also prevents repeating the same validation or calculation logic in multiple places.

**Q8. What does `if __name__ == "__main__":` do at the bottom of `budget_buddy.py`?**
It makes sure `main()` runs automatically only when we execute `python budget_buddy.py` directly. If another script imports our functions to test them, the interactive menu will not start unexpectedly.
