# BudgetBuddy — Beginner-Friendly Code Guide

Welcome! This guide explains how **BudgetBuddy (Terminal Edition)** works in plain everyday English so you can read it in 5 minutes and confidently explain every file during your demo or viva.

## How to Run
Open a terminal inside this project folder and run:
```powershell
python main.py
```
No `pip install` is needed. The entire app uses only Python's built-in standard library (`csv`, `json`, `os`, `datetime`) plus ANSI terminal colors.

---

## Project Architecture (How Everything Connects)

```text
                       +-------------------+
                       |      main.py      |
                       |   (Starts App)    |
                       +---------+---------+
                                 |
                    loads data & launches CLI
                                 |
         +-----------------------+-----------------------+
         |                                               |
         v                                               v
+------------------+                           +-------------------+
|     cli.py       | ---- calls logic in ----> |  users_income.py  |
| (ANSI Colors,    |                           |    expenses.py    |
|  ASCII Tables &  |                           |   analytics.py    |
|  Bar Charts)     |                           +-------------------+
+--------+---------+
         |
   reads & writes files via
         |
         v
+------------------+       +---------------------------------------+
|    storage.py    | <---> | data/income.csv                       |
|  (CSV, JSON, &   |       | data/expenses.json                    |
|   .txt Reports)  |       | data/users.json                       |
+------------------+       | data/budgets.json                     |
                           | reports/budget_report.txt             |
                           +---------------------------------------+
```

- **Logic files** (`storage.py`, `users_income.py`, `expenses.py`, `analytics.py`) contain only plain functions, lists, and dictionaries—no display/menu code at all.
- **`cli.py`** handles menus (Sections A, B, C, D), ANSI colors, box borders, formatted ASCII tables, and horizontal bar charts, calling the logic files for every action.
- **`main.py`** simply loads saved records and starts the terminal menu.

---

## File-by-File Breakdown

### 1. `main.py`
The starting point of the program.
- **`main()`**:
  - *Inputs:* None
  - *What it does:* Calls `storage.load_all_data()` to read saved files, then hands that dictionary to `cli.run_app()`.
  - *Output:* Starts the interactive BudgetBuddy terminal menu.

### 2. `storage.py`
Handles saving and loading all files inside `data/` and `reports/`.
- **`ensure_folders()`**: Creates `data/` and `reports/` if they do not exist yet.
- **`load_income()` / `save_income(income_list)`**:
  - *Inputs:* List of income dicts when saving.
  - *What it does:* Reads/writes `data/income.csv` using `csv.DictReader` / `csv.DictWriter`.
  - *Output:* List of income dicts (on load) or saved file path (on save).
- **`load_expenses()` / `save_expenses(expense_list)`**:
  - *Inputs:* List of expense dicts when saving.
  - *What it does:* Reads/writes `data/expenses.json` using `json.load` / `json.dump`.
  - *Output:* List of expense dicts (on load) or saved file path (on save).
- **`load_users()` / `save_users(users_list, active_user_id)`**:
  - Persists registered users and which user is currently active in `data/users.json`.
- **`load_budgets()` / `save_budgets(budgets_dict)`**:
  - Persists monthly spending limits (`{"2026-12": 24000.0}`) in `data/budgets.json`.
- **`load_all_data()` / `save_all_data(data)`**:
  - Shortcut functions to load or save all four files in one call.
- **`save_text_report(report_text)`**:
  - Writes the formatted report string to `reports/budget_report.txt`.
- **`build_sample_data()`**:
  - Returns realistic demo users, income, expenses, and budgets (with `2026-12` intentionally over its limit so judges immediately see the red alert banner and highlighted rows).

### 3. `users_income.py`
Manages validation, users, and income records.
- **Validation helpers**:
  - `is_valid_date(date_text)`: Checks real `YYYY-MM-DD` dates using `datetime.strptime`.
  - `is_valid_month(month_text)`: Checks valid `YYYY-MM` months.
  - `parse_positive_amount(amount_text)`: Converts text to a float and rejects blanks, letters, zero, or negative numbers.
  - `is_valid_contact(contact_text)`: Ensures contact numbers have 7–15 digits.
- **User functions**:
  - `find_user_index(users_list, user_id)`: Finds a user's position (or `-1` if missing).
  - `get_active_user(users_list, active_user_id)`: Returns the active user dictionary (or `None`).
  - `register_user(users_list, user_id, name, contact)`: Validates fields, prevents duplicate IDs, and adds the user. Returns `(ok, message)`.
  - `switch_active_user(users_list, user_id)`: Checks the user exists and returns `(ok, message, active_user_id)`.
- **Income functions**:
  - `find_income_index(income_list, income_id)`: Finds an income row by ID.
  - `add_income(...)`: Validates and appends a new income record (`income_id`, `source`, `date`, `amount`).
  - `update_income(...)`: Updates an existing income record matching `income_id`.
  - `delete_income(...)`: Removes an income record matching `income_id`.
  - `get_income_for_month(income_list, month_text)`: Filters income records matching `YYYY-MM`.
  - `calculate_total_income(income_list, month=None)`: Adds up all income (or only one month).
  - `calculate_source_wise_income(income_list, month=None)`: Groups income by source (`{"Salary": 28000, ...}`), sorted highest first.

### 4. `expenses.py`
Manages expense CRUD, search, and monthly budget limit alerts.
- **`find_expense_index(expense_list, expense_id)`**: Finds an expense's index by ID (case-insensitive).
- **`add_expense(...)`**: Validates ID uniqueness, category, description, date, and positive amount, then adds the expense.
- **`update_expense(...)`**: Replaces an existing expense's category, description, date, and amount.
- **`delete_expense(...)`**: Removes an expense by ID.
- **`search_expenses(expense_list, query)`**: Returns expenses where the search text appears in either `expense_id` or `category`.
- **`set_monthly_budget(budgets_dict, month_text, limit_text)`**: Saves a spending limit for a `YYYY-MM` month.
- **`get_monthly_budget(budgets_dict, month_text)`**: Returns the month's limit float or `None`.
- **`get_expenses_for_month(expense_list, month_text)`**: Filters expenses matching `YYYY-MM`.
- **`calculate_monthly_total(expense_list, month_text)`**: Sums expenses for that month.
- **`check_budget_status(expense_list, budgets_dict, month_text)`**: Compares spent vs. limit and returns a dictionary with `is_exceeded`, `remaining`, `exceeded_by`, and `status_text`.
- **`get_exceeded_months(...)`**: Lists every month whose spending went over its limit.
- **`get_exceeded_expense_ids(...)`**: Returns a set of `expense_id` values belonging to exceeded months so the CLI can highlight those rows in red.

### 5. `analytics.py`
Calculates insights and builds the printable text report.
- **`get_available_months(...)`**: Collects every unique `YYYY-MM` month across income, expenses, budgets, and today's month.
- **`calculate_total_expenses(expense_list, month=None)`**: Sums expenses (all-time or for one month).
- **`calculate_total_savings(income_list, expense_list, month=None)`**: `Total Income - Total Expenses`.
- **`get_category_totals(expense_list, month=None)`**: Groups expenses by category, sorted highest first.
- **`get_top_spending_categories(expense_list, top_n=3, month=None)`**: Returns the top 3 `(category, amount)` pairs.
- **`get_highest_expense(expense_list, month=None)`**: Finds the single biggest expense record (or `None` if empty).
- **`calculate_average_daily_expense(expense_list, month=None)`**: Divides total spending by the number of unique days with expenses. Safely returns `(0.0, 0)` when there is no data so it never crashes with `ZeroDivisionError`.
- **`compare_income_and_expense(...)`**: Returns income, expenses, savings, savings rate `%`, and `"Surplus"`, `"Deficit"`, or `"Balanced"`.
- **`generate_budget_report_text(...)`**: Combines user details, budget status, income summary, expense breakdown, savings, and budget alerts into a clean aligned text report.

### 6. `cli.py`
Builds the clean, color-coded terminal interface organized into 4 numbered sections:
1. **Section A – User & Income Management**: Register/switch users, add/update/delete income, view income history, total income, and source-wise bar chart.
2. **Section B – Expense Management & Budget Limits**: Add/update/delete expenses, search by ID or category, set monthly spending limits, and view red-highlighted overspending alerts.
3. **Section C – Financial Analytics & Charts**: Full analytics dashboard, top 3 categories, monthly expense total, total savings, highest single expense, average daily expense, and income vs. expenditure comparison with horizontal bar charts.
4. **Section D – Reports & Data Management**: Preview formatted monthly reports, export `reports/budget_report.txt`, save/reload files, inspect file status, and load demo sample data.

Every invalid input prints a friendly colored warning instead of crashing, and every change auto-saves immediately to `data/`.

---

## How Key Python Features Work Here

### `csv.DictWriter` and `csv.DictReader`
CSV files store tables as plain text rows separated by commas.
- **`csv.DictWriter`** writes each Python dictionary (like `{"income_id": "INC001", "source": "Salary", ...}`) as one row with column headers at the top.
- **`csv.DictReader`** reads each row back into a Python dictionary using those headers as keys. Because CSV stores everything as text, we convert `"amount"` back with `float(...)`.

### `json.dump` and `json.load`
JSON stores Python lists and dictionaries directly in a readable `.json` file.
- **`json.dump(data, file, indent=4)`** converts our Python list/dict into nicely indented JSON text.
- **`json.load(file)`** reads that text right back into Python lists, dictionaries, and numbers.

### ANSI Colors, ASCII Tables & Horizontal Bar Charts
- **ANSI Color Codes**: Special strings like `"\033[92m"` (green) and `"\033[91m"` (red) tell the terminal to color the text, followed by `"\033[0m"` to reset back to normal. Calling `os.system("")` turns them on cleanly in Windows PowerShell and Command Prompt.
- **Formatted ASCII Tables (`print_table`)**: Measures the longest text in each column, pads every cell to line up neatly, and draws `+---+---+` borders around the rows (coloring exceeded-budget rows red and safe rows green).
- **Horizontal Bar Charts (`print_bar_chart`)**: Finds the largest value (`max_value`), scales each bar using `round((value / max_value) * max_bar_width)`, and prints `#` blocks next to the label and formatted rupee amount.
