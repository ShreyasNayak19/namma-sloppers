"""
cli.py - Clean, color-coded terminal interface for BudgetBuddy.

Uses only Python's built-in os and datetime modules (plus ANSI color codes)
to draw box borders, formatted ASCII tables, and horizontal bar charts.
All calculations and file I/O are delegated to:
- storage.py
- users_income.py
- expenses.py
- analytics.py
"""

from datetime import datetime
import os

import analytics
import expenses as exp_mod
import storage
import users_income as ui_mod


# ---------------------------------------------------------------------------
# ANSI Color Codes (Enabled cleanly on Windows 10/11, macOS, and Linux)
# ---------------------------------------------------------------------------

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

CYAN = "\033[96m"
BLUE = "\033[94m"
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
MAGENTA = "\033[95m"
WHITE = "\033[97m"

BG_RED = "\033[41m"
BG_GREEN = "\033[42m"
BG_BLUE = "\033[44m"

APP_WIDTH = 78


def enable_ansi_colors():
    """Enable ANSI color escape sequences on Windows Command Prompt/PowerShell."""
    if os.name == "nt":
        os.system("")


def color_text(text, color_code):
    """Wrap text in an ANSI color code and reset afterwards."""
    return f"{color_code}{text}{RESET}"


def clear_screen():
    """Clear the terminal screen neatly."""
    os.system("cls" if os.name == "nt" else "clear")


def format_money(amount):
    """Format a number in rupees using ASCII-safe 'Rs.' notation."""
    value = float(amount)
    sign = "-" if value < 0 else ""
    return f"{sign}Rs. {abs(value):,.2f}"


# ---------------------------------------------------------------------------
# ASCII Drawing Helpers (Box Headers, Tables, Horizontal Bar Charts)
# ---------------------------------------------------------------------------

def print_box_header(title, subtitle="", width=APP_WIDTH):
    """Print a bold bordered title box at the top of a screen."""
    inner = width - 2
    border = "+" + ("=" * inner) + "+"
    print(color_text(border, CYAN + BOLD))
    print(
        color_text("|", CYAN + BOLD)
        + color_text(title.center(inner), WHITE + BOLD)
        + color_text("|", CYAN + BOLD)
    )
    if subtitle:
        print(
            color_text("|", CYAN + BOLD)
            + color_text(subtitle.center(inner), DIM + WHITE)
            + color_text("|", CYAN + BOLD)
        )
    print(color_text(border, CYAN + BOLD))


def print_section_box(title, lines, border_color=BLUE, width=APP_WIDTH):
    """Print a simple labeled box containing one or more plain-text lines."""
    inner = width - 4
    top = "+" + ("-" * (width - 2)) + "+"
    print(color_text(top, border_color))
    if title:
        header_line = f" {title} "
        print(
            color_text("| ", border_color)
            + color_text(header_line.ljust(inner), BOLD + WHITE)
            + color_text(" |", border_color)
        )
        print(color_text("+" + ("-" * (width - 2)) + "+", border_color))

    for raw_line in lines:
        text = str(raw_line)
        if len(text) > inner:
            text = text[: inner - 3] + "..."
        print(
            color_text("| ", border_color)
            + text.ljust(inner)
            + color_text(" |", border_color)
        )
    print(color_text(top, border_color))


def print_alert_banner(message, is_danger=True):
    """Print a high-visibility colored alert banner."""
    width = APP_WIDTH
    inner = width - 4
    bg = BG_RED + WHITE + BOLD if is_danger else BG_GREEN + WHITE + BOLD
    line = f" {message} "
    if len(line) > inner:
        line = line[: inner - 3] + "..."
    border = "+" + ("-" * (width - 2)) + "+"
    color = RED + BOLD if is_danger else GREEN + BOLD
    print(color_text(border, color))
    print(color_text("|", color) + bg + line.center(width - 2) + RESET + color_text("|", color))
    print(color_text(border, color))


def print_success(message):
    print(color_text(f"\n[OK] {message}", GREEN + BOLD))


def print_warning(message):
    print(color_text(f"\n[WARNING] {message}", YELLOW + BOLD))


def print_error(message):
    print(color_text(f"\n[ERROR] {message}", RED + BOLD))


def print_table(headers, rows, alignments=None, row_colors=None):
    """
    Print a crisp, auto-sized ASCII table with optional alignment and row colors.

    alignments: list of 'l', 'r', or 'c' for each column.
    row_colors: list of ANSI color strings (same length as rows), or None.
    """
    if not rows:
        print(color_text("  (No records to display.)", DIM + WHITE))
        return

    col_count = len(headers)
    if not alignments:
        alignments = ["l"] * col_count

    # Find widest text in each column
    widths = []
    for col in range(col_count):
        max_len = len(str(headers[col]))
        for row in rows:
            cell_len = len(str(row[col]))
            if cell_len > max_len:
                max_len = cell_len
        widths.append(max_len)

    # Cap wide columns slightly so tables fit cleanly in standard terminals
    for col in range(col_count):
        if widths[col] > 30:
            widths[col] = 30

    def format_cell(text, width, align):
        clean = str(text)
        if len(clean) > width:
            clean = clean[: width - 3] + "..."
        if align == "r":
            return clean.rjust(width)
        if align == "c":
            return clean.center(width)
        return clean.ljust(width)

    border_parts = ["-" * (w + 2) for w in widths]
    border = "+" + "+".join(border_parts) + "+"

    print(color_text(border, CYAN))
    header_cells = [
        format_cell(headers[i], widths[i], alignments[i]) for i in range(col_count)
    ]
    print(
        color_text("| ", CYAN)
        + color_text(" | ".join(header_cells), BOLD + WHITE)
        + color_text(" |", CYAN)
    )
    print(color_text(border, CYAN))

    for row_index, row in enumerate(rows):
        cells = [
            format_cell(row[i], widths[i], alignments[i]) for i in range(col_count)
        ]
        line = " | ".join(cells)
        color = row_colors[row_index] if row_colors and row_index < len(row_colors) else ""
        if color:
            print(color_text("|", CYAN) + f" {color}{line}{RESET} " + color_text("|", CYAN))
        else:
            print(color_text("|", CYAN) + f" {line} " + color_text("|", CYAN))

    print(color_text(border, CYAN))


def print_bar_chart(title, items, bar_color=CYAN, max_bar_width=30, empty_text="No data yet."):
    """
    Draw a clean horizontal ASCII bar chart with labeled amounts.

    items: list of (label, value) pairs.
    """
    print(color_text(f"\n{title}", BOLD + WHITE))
    print(color_text("-" * APP_WIDTH, DIM + WHITE))

    if not items:
        print(color_text(f"  {empty_text}", DIM + WHITE))
        return

    max_value = 0.0
    max_label_len = 0
    for label, value in items:
        if float(value) > max_value:
            max_value = float(value)
        if len(str(label)) > max_label_len:
            max_label_len = len(str(label))

    if max_value <= 0:
        print(color_text(f"  {empty_text}", DIM + WHITE))
        return

    label_width = min(max(max_label_len, 8), 18)

    for label, raw_value in items:
        value = max(float(raw_value), 0.0)
        short_label = str(label)
        if len(short_label) > label_width:
            short_label = short_label[: label_width - 2] + ".."

        bar_length = int(round((value / max_value) * max_bar_width))
        if value > 0 and bar_length == 0:
            bar_length = 1
        filled_bar = "#" * bar_length
        empty_pad = "." * (max_bar_width - bar_length)

        print(
            f"  {short_label.ljust(label_width)} | "
            f"{color_text(filled_bar, bar_color + BOLD)}"
            f"{color_text(empty_pad, DIM + WHITE)} | "
            f"{color_text(format_money(value), BOLD + WHITE)}"
        )


def prompt_input(label, default=""):
    """Prompt the user cleanly. Pressing Enter returns the default if provided."""
    if default != "":
        prompt_str = f"{color_text('>', CYAN + BOLD)} {label} [{color_text(default, YELLOW)}]: "
    else:
        prompt_str = f"{color_text('>', CYAN + BOLD)} {label}: "
    raw = input(prompt_str).strip()
    if raw == "" and default != "":
        return str(default)
    return raw


def prompt_yes_no(label):
    """Ask a simple yes/no question and return True for y/yes."""
    answer = input(f"{color_text('?', YELLOW + BOLD)} {label} (y/n): ").strip().lower()
    return answer in ("y", "yes")


def pause():
    """Wait for the user to press Enter before returning to the menu."""
    print()
    input(color_text("Press Enter to continue...", DIM + WHITE))


def print_status_summary(data, active_month):
    """Display the top KPI summary box and budget alert banner on the main menu."""
    active_user = ui_mod.get_active_user(data["users"], data["active_user_id"])
    user_display = (
        f"{active_user['name']} ({active_user['user_id']})"
        if active_user
        else "None registered"
    )

    comp = analytics.compare_income_and_expense(data["income"], data["expenses"], active_month)
    all_comp = analytics.compare_income_and_expense(data["income"], data["expenses"])
    budget = exp_mod.check_budget_status(data["expenses"], data["budgets"], active_month)

    savings_color = GREEN + BOLD if comp["savings"] >= 0 else RED + BOLD
    if budget["limit"] is None:
        budget_text = color_text("No Limit Set", YELLOW + BOLD)
    elif budget["is_exceeded"]:
        budget_text = color_text(
            f"EXCEEDED by {format_money(budget['exceeded_by'])}", RED + BOLD
        )
    else:
        budget_text = color_text(
            f"SAFE ({format_money(budget['remaining'])} left)", GREEN + BOLD
        )

    top_border = "+" + ("-" * (APP_WIDTH - 2)) + "+"
    inner_width = APP_WIDTH - 4
    prefix = "Active User : "
    user_fit = user_display
    max_user_len = inner_width - len(prefix)
    if len(user_fit) > max_user_len:
        user_fit = user_fit[: max_user_len - 3] + "..."
    user_pad = " " * (max_user_len - len(user_fit))

    all_sav_text = format_money(all_comp["savings"])
    month_plain = f"Active Month: {active_month}   All-Time Savings: {all_sav_text}"
    month_pad = " " * max(inner_width - len(month_plain), 0)
    all_sav_color = GREEN + BOLD if all_comp["savings"] >= 0 else RED + BOLD

    print(color_text(top_border, BLUE))
    print(
        color_text("| ", BLUE)
        + prefix
        + color_text(user_fit, BOLD + WHITE)
        + user_pad
        + color_text(" |", BLUE)
    )
    print(
        color_text("| ", BLUE)
        + "Active Month: "
        + color_text(active_month, BOLD + YELLOW)
        + "   All-Time Savings: "
        + color_text(all_sav_text, all_sav_color)
        + month_pad
        + color_text(" |", BLUE)
    )
    print(color_text(top_border, BLUE))

    kpi_headers = [
        f"Income ({active_month})",
        f"Expenses ({active_month})",
        f"Savings ({active_month})",
        f"Budget Status",
    ]
    kpi_status = (
        "No Limit"
        if budget["limit"] is None
        else ("OVER LIMIT" if budget["is_exceeded"] else "Within Limit")
    )
    kpi_row = [
        format_money(comp["total_income"]),
        format_money(comp["total_expenses"]),
        format_money(comp["savings"]),
        kpi_status,
    ]
    row_color = RED + BOLD if budget["is_exceeded"] else (GREEN + BOLD if comp["savings"] >= 0 else RED + BOLD)
    print_table(kpi_headers, [kpi_row], ["r", "r", "r", "c"], [row_color])

    if budget["is_exceeded"]:
        print_alert_banner(
            f"ALERT: {active_month} spending ({format_money(budget['spent'])}) "
            f"exceeded limit ({format_money(budget['limit'])})!",
            is_danger=True,
        )
    elif budget["limit"] is not None:
        print(f"  Budget Detail: {budget_text}  (Limit: {format_money(budget['limit'])})")

    # Check if any *other* month is over budget
    other_exceeded = [
        m["month"]
        for m in exp_mod.get_exceeded_months(data["expenses"], data["budgets"])
        if m["month"] != active_month
    ]
    if other_exceeded:
        print(
            color_text(
                f"  Note: Other month(s) exceeding budget limit: {', '.join(other_exceeded)}",
                RED + BOLD,
            )
        )


def pick_month(data, current_month, prompt_label="Month (YYYY-MM)"):
    """Show available months briefly and prompt for a valid YYYY-MM month."""
    months = analytics.get_available_months(
        data["income"], data["expenses"], data["budgets"]
    )
    print(color_text(f"  Available months: {', '.join(months)}", DIM + WHITE))
    chosen = prompt_input(prompt_label, default=current_month)
    if not ui_mod.is_valid_month(chosen):
        print_warning("Invalid month format. Expected YYYY-MM (for example, 2026-12).")
        return None
    return chosen


def print_menu_options(options):
    """Print a clean numbered menu list from (key, label) pairs."""
    print()
    for key, label in options:
        key_badge = color_text(f"[{key}]", CYAN + BOLD) if key != "0" else color_text(f"[{key}]", YELLOW + BOLD)
        print(f"  {key_badge}  {label}")
    print()


# ---------------------------------------------------------------------------
# Section A: User and Income Management
# ---------------------------------------------------------------------------

def show_users_table(data):
    """Display all registered users and highlight the active user."""
    rows = []
    colors = []
    for user in data["users"]:
        is_active = user["user_id"] == data["active_user_id"]
        rows.append([
            user["user_id"],
            user["name"],
            user["contact"],
            "ACTIVE" if is_active else "-",
        ])
        colors.append(GREEN + BOLD if is_active else "")
    print_table(["User ID", "Name", "Contact Number", "Status"], rows, ["c", "l", "c", "c"], colors)


def show_income_table(data):
    """Display complete income history and total income."""
    sorted_income = sorted(data["income"], key=lambda r: r["date"], reverse=True)
    rows = [
        [item["income_id"], item["source"], item["date"], format_money(item["amount"])]
        for item in sorted_income
    ]
    print_table(["Income ID", "Source", "Date", "Amount"], rows, ["c", "l", "c", "r"])
    total = ui_mod.calculate_total_income(data["income"])
    print(color_text(f"\n  Total Income (All Records): {format_money(total)}", GREEN + BOLD))


def menu_section_a(data, state):
    """Section A submenu: User & Income Management."""
    while True:
        clear_screen()
        print_box_header("SECTION A - USER & INCOME MANAGEMENT", "Register users & track income")
        active_user = ui_mod.get_active_user(data["users"], data["active_user_id"])
        if active_user:
            print(color_text(f"  Active User: {active_user['name']} ({active_user['user_id']})", GREEN + BOLD))
        else:
            print(color_text("  Active User: None registered yet", YELLOW))

        print_menu_options([
            ("1", "Register New User (User ID, Name, Contact Number)"),
            ("2", "View Users & Switch Active User"),
            ("3", "Record New Income (Income ID, Source, Date, Amount)"),
            ("4", "View Complete Income History & Total Income"),
            ("5", "Update Income Record by Income ID"),
            ("6", "Delete Income Record by Income ID"),
            ("7", "View Source-wise Income (Table + Bar Chart)"),
            ("0", "Back to Main Menu"),
        ])

        choice = prompt_input("Choose option")

        if choice == "0":
            break

        elif choice == "1":
            print(color_text("\n--- Register New User ---", BOLD + WHITE))
            user_id = prompt_input("User ID (e.g. U001)")
            name = prompt_input("Full Name")
            contact = prompt_input("Contact Number (7-15 digits)")
            ok, msg = ui_mod.register_user(data["users"], user_id, name, contact)
            if ok:
                data["active_user_id"] = user_id.strip()
                storage.save_users(data["users"], data["active_user_id"])
                print_success(msg + " Set as active user.")
            else:
                print_warning(msg)
            pause()

        elif choice == "2":
            print(color_text("\n--- Registered Users ---", BOLD + WHITE))
            show_users_table(data)
            if data["users"] and prompt_yes_no("Switch active user?"):
                target_id = prompt_input("Enter User ID to activate")
                ok, msg, new_id = ui_mod.switch_active_user(data["users"], target_id)
                if ok:
                    data["active_user_id"] = new_id
                    storage.save_users(data["users"], data["active_user_id"])
                    print_success(msg)
                else:
                    print_warning(msg)
            pause()

        elif choice == "3":
            print(color_text("\n--- Record New Income ---", BOLD + WHITE))
            today = datetime.now().strftime("%Y-%m-%d")
            income_id = prompt_input("Income ID (e.g. INC001)")
            source = prompt_input("Source (e.g. Salary, Freelance, Scholarship)")
            date_text = prompt_input("Date (YYYY-MM-DD)", default=today)
            amount_text = prompt_input("Amount (Rs.)")
            ok, msg = ui_mod.add_income(data["income"], income_id, source, date_text, amount_text)
            if ok:
                storage.save_income(data["income"])
                state["active_month"] = date_text.strip()[:7]
                print_success(msg + " Saved to data/income.csv.")
            else:
                print_warning(msg)
            pause()

        elif choice == "4":
            print(color_text("\n--- Complete Income History ---", BOLD + WHITE))
            show_income_table(data)
            pause()

        elif choice == "5":
            print(color_text("\n--- Update Income Record ---", BOLD + WHITE))
            show_income_table(data)
            if not data["income"]:
                pause()
                continue
            income_id = prompt_input("\nEnter Income ID to update")
            idx = ui_mod.find_income_index(data["income"], income_id)
            if idx < 0:
                print_warning(f"Income ID '{income_id}' not found.")
                pause()
                continue
            current = data["income"][idx]
            print(color_text("  Press Enter to keep the current value.", DIM + WHITE))
            source = prompt_input("New Source", default=current["source"])
            date_text = prompt_input("New Date (YYYY-MM-DD)", default=current["date"])
            amount_text = prompt_input("New Amount (Rs.)", default=str(current["amount"]))
            ok, msg = ui_mod.update_income(data["income"], income_id, source, date_text, amount_text)
            if ok:
                storage.save_income(data["income"])
                print_success(msg + " Saved to data/income.csv.")
            else:
                print_warning(msg)
            pause()

        elif choice == "6":
            print(color_text("\n--- Delete Income Record ---", BOLD + WHITE))
            show_income_table(data)
            if not data["income"]:
                pause()
                continue
            income_id = prompt_input("\nEnter Income ID to delete")
            if prompt_yes_no(f"Delete income record '{income_id}'?"):
                ok, msg = ui_mod.delete_income(data["income"], income_id)
                if ok:
                    storage.save_income(data["income"])
                    print_success(msg)
                else:
                    print_warning(msg)
            pause()

        elif choice == "7":
            print(color_text("\n--- Source-wise Income Breakdown ---", BOLD + WHITE))
            source_totals = ui_mod.calculate_source_wise_income(data["income"])
            rows = [[src, format_money(amt)] for src, amt in source_totals.items()]
            print_table(["Income Source", "Total Amount"], rows, ["l", "r"])
            print_bar_chart(
                "Source-wise Income (All-Time)",
                list(source_totals.items()),
                bar_color=GREEN,
                empty_text="No income records yet.",
            )
            pause()

        else:
            print_error("Invalid option. Enter a number from 0 to 7.")
            pause()


# ---------------------------------------------------------------------------
# Section B: Expense Management & Budget Limits
# ---------------------------------------------------------------------------

def show_expenses_table(expense_list, budgets_dict, title=None):
    """Display expenses in a formatted table with red highlighting for over-budget months."""
    if title:
        print(color_text(f"\n--- {title} ---", BOLD + WHITE))

    sorted_expenses = sorted(expense_list, key=lambda r: r["date"], reverse=True)
    exceeded_ids = exp_mod.get_exceeded_expense_ids(expense_list, budgets_dict)

    rows = []
    row_colors = []
    total = 0.0
    for item in sorted_expenses:
        total += float(item["amount"])
        month_key = item["date"][:7]
        if item["expense_id"] in exceeded_ids:
            flag = "OVER LIMIT"
            color = RED + BOLD
        elif month_key in budgets_dict:
            flag = "Within Limit"
            color = GREEN
        else:
            flag = "No Limit"
            color = ""
        rows.append([
            item["expense_id"],
            item["category"],
            item["description"],
            item["date"],
            format_money(item["amount"]),
            flag,
        ])
        row_colors.append(color)

    print_table(
        ["Expense ID", "Category", "Description", "Date", "Amount", "Budget Status"],
        rows,
        ["c", "l", "l", "c", "r", "c"],
        row_colors,
    )
    print(
        f"\n  Showing {len(sorted_expenses)} expense(s)  |  "
        f"Total: {color_text(format_money(total), YELLOW + BOLD)}"
    )
    if exceeded_ids:
        print(color_text("  Red rows = expenses in a month that exceeded its budget limit.", RED))


def show_budget_overview_table(data):
    """Print budget status for every configured month."""
    rows = []
    colors = []
    for month_key in sorted(data["budgets"].keys(), reverse=True):
        info = exp_mod.check_budget_status(data["expenses"], data["budgets"], month_key)
        if info["is_exceeded"]:
            rem_text = f"-{format_money(info['exceeded_by'])} over"
            status_text = "EXCEEDED"
            colors.append(RED + BOLD)
        else:
            rem_text = f"{format_money(info['remaining'])} left"
            status_text = "SAFE"
            colors.append(GREEN + BOLD)
        rows.append([
            month_key,
            format_money(info["limit"]),
            format_money(info["spent"]),
            rem_text,
            status_text,
        ])
    print_table(
        ["Month", "Limit", "Spent", "Remaining / Over", "Status"],
        rows,
        ["c", "r", "r", "r", "c"],
        colors,
    )


def menu_section_b(data, state):
    """Section B submenu: Expense Management & Budget Limits."""
    while True:
        clear_screen()
        print_box_header(
            "SECTION B - EXPENSE MANAGEMENT & BUDGET",
            "Track expenses, search records, set limits & spot overspending",
        )
        print_menu_options([
            ("1", "Record New Expense (ID, Category, Description, Date, Amount)"),
            ("2", "Display All Expenses (Overspending highlighted in RED)"),
            ("3", "Search Expenses by Expense ID or Category"),
            ("4", "Update Expense Record by Expense ID"),
            ("5", "Delete Expense Record by Expense ID"),
            ("6", "Set Monthly Spending Limit (YYYY-MM)"),
            ("7", "Check Budget Status & Exceeded Months"),
            ("0", "Back to Main Menu"),
        ])

        choice = prompt_input("Choose option")

        if choice == "0":
            break

        elif choice == "1":
            print(color_text("\n--- Record New Expense ---", BOLD + WHITE))
            today = datetime.now().strftime("%Y-%m-%d")
            expense_id = prompt_input("Expense ID (e.g. EXP001)")
            category = prompt_input("Category (e.g. Food, Rent, Transport, Shopping)")
            description = prompt_input("Description")
            date_text = prompt_input("Date (YYYY-MM-DD)", default=today)
            amount_text = prompt_input("Amount (Rs.)")
            ok, msg = exp_mod.add_expense(
                data["expenses"], expense_id, category, description, date_text, amount_text
            )
            if ok:
                storage.save_expenses(data["expenses"])
                month_key = date_text.strip()[:7]
                state["active_month"] = month_key
                print_success(msg + " Saved to data/expenses.json.")

                status = exp_mod.check_budget_status(data["expenses"], data["budgets"], month_key)
                if status["is_exceeded"]:
                    print()
                    print_alert_banner(
                        f"ALERT: {month_key} spent {format_money(status['spent'])} "
                        f"> limit {format_money(status['limit'])} "
                        f"(over by {format_money(status['exceeded_by'])})",
                        is_danger=True,
                    )
            else:
                print_warning(msg)
            pause()

        elif choice == "2":
            show_expenses_table(data["expenses"], data["budgets"], title="All Expense Records")
            pause()

        elif choice == "3":
            print(color_text("\n--- Search Expenses ---", BOLD + WHITE))
            query = prompt_input("Enter Expense ID or Category keyword")
            matches = exp_mod.search_expenses(data["expenses"], query)
            show_expenses_table(
                matches,
                data["budgets"],
                title=f"Search Results for '{query}'",
            )
            pause()

        elif choice == "4":
            show_expenses_table(data["expenses"], data["budgets"], title="Update Expense Record")
            if not data["expenses"]:
                pause()
                continue
            expense_id = prompt_input("\nEnter Expense ID to update")
            idx = exp_mod.find_expense_index(data["expenses"], expense_id)
            if idx < 0:
                print_warning(f"Expense ID '{expense_id}' not found.")
                pause()
                continue
            current = data["expenses"][idx]
            print(color_text("  Press Enter to keep the current value.", DIM + WHITE))
            category = prompt_input("New Category", default=current["category"])
            description = prompt_input("New Description", default=current["description"])
            date_text = prompt_input("New Date (YYYY-MM-DD)", default=current["date"])
            amount_text = prompt_input("New Amount (Rs.)", default=str(current["amount"]))
            ok, msg = exp_mod.update_expense(
                data["expenses"], expense_id, category, description, date_text, amount_text
            )
            if ok:
                storage.save_expenses(data["expenses"])
                print_success(msg + " Saved to data/expenses.json.")
            else:
                print_warning(msg)
            pause()

        elif choice == "5":
            show_expenses_table(data["expenses"], data["budgets"], title="Delete Expense Record")
            if not data["expenses"]:
                pause()
                continue
            expense_id = prompt_input("\nEnter Expense ID to delete")
            if prompt_yes_no(f"Delete expense '{expense_id}'?"):
                ok, msg = exp_mod.delete_expense(data["expenses"], expense_id)
                if ok:
                    storage.save_expenses(data["expenses"])
                    print_success(msg + " Updated data/expenses.json.")
                else:
                    print_warning(msg)
            pause()

        elif choice == "6":
            print(color_text("\n--- Set Monthly Spending Limit ---", BOLD + WHITE))
            month_key = prompt_input("Month (YYYY-MM)", default=state["active_month"])
            limit_text = prompt_input("Spending Limit (Rs.)")
            ok, msg = exp_mod.set_monthly_budget(data["budgets"], month_key, limit_text)
            if ok:
                storage.save_budgets(data["budgets"])
                state["active_month"] = month_key.strip()
                print_success(msg + " Saved to data/budgets.json.")
                status = exp_mod.check_budget_status(data["expenses"], data["budgets"], month_key.strip())
                if status["is_exceeded"]:
                    print()
                    print_alert_banner(
                        f"ALERT: {month_key} already exceeded limit by {format_money(status['exceeded_by'])}!",
                        is_danger=True,
                    )
            else:
                print_warning(msg)
            pause()

        elif choice == "7":
            print(color_text("\n--- Monthly Budget Status Overview ---", BOLD + WHITE))
            show_budget_overview_table(data)
            exceeded = exp_mod.get_exceeded_months(data["expenses"], data["budgets"])
            if exceeded:
                print()
                for info in exceeded:
                    print(
                        color_text(
                            f"  [OVER] {info['month']}: Spent {format_money(info['spent'])} "
                            f"vs Limit {format_money(info['limit'])} "
                            f"(Exceeded by {format_money(info['exceeded_by'])})",
                            RED + BOLD,
                        )
                    )
                flagged = exp_mod.get_exceeded_expense_ids(data["expenses"], data["budgets"])
                flagged_records = [r for r in data["expenses"] if r["expense_id"] in flagged]
                show_expenses_table(
                    flagged_records,
                    data["budgets"],
                    title="Expenses in Exceeded Month(s)",
                )
            elif data["budgets"]:
                print_success("All configured months are safely within their budget limits!")
            pause()

        else:
            print_error("Invalid option. Enter a number from 0 to 7.")
            pause()


# ---------------------------------------------------------------------------
# Section C: Financial Analytics & Charts
# ---------------------------------------------------------------------------

def show_full_analytics_dashboard(data, month):
    """Display all 6 Section C analytics together with ASCII horizontal bar charts."""
    inc = data["income"]
    exp = data["expenses"]
    budgets = data["budgets"]

    comp = analytics.compare_income_and_expense(inc, exp, month)
    all_comp = analytics.compare_income_and_expense(inc, exp)
    top3 = analytics.get_top_spending_categories(exp, 3, month)
    highest = analytics.get_highest_expense(exp, month)
    avg_daily, active_days = analytics.calculate_average_daily_expense(exp, month)
    budget = exp_mod.check_budget_status(exp, budgets, month)
    src_totals = ui_mod.calculate_source_wise_income(inc, month)

    print_box_header(f"FINANCIAL ANALYTICS DASHBOARD - {month}", "Complete summary & charts")

    if budget["is_exceeded"]:
        print_alert_banner(
            f"BUDGET EXCEEDED in {month}: Spent {format_money(budget['spent'])} / Limit {format_money(budget['limit'])}",
            is_danger=True,
        )
    elif budget["limit"] is not None:
        print_alert_banner(
            f"WITHIN BUDGET in {month}: {format_money(budget['remaining'])} left of {format_money(budget['limit'])}",
            is_danger=False,
        )

    # Side-by-side summary table
    summary_rows = [
        ["Monthly Income", format_money(comp["total_income"]), format_money(all_comp["total_income"])],
        ["Monthly Expenses", format_money(comp["total_expenses"]), format_money(all_comp["total_expenses"])],
        [
            "Total Savings",
            format_money(comp["savings"]),
            format_money(all_comp["savings"]),
        ],
        [
            "Savings Rate / Status",
            f"{comp['savings_rate_pct']:.1f}% ({comp['comparison_status']})",
            f"{all_comp['savings_rate_pct']:.1f}% ({all_comp['comparison_status']})",
        ],
        [
            "Avg Daily Expense",
            f"{format_money(avg_daily)} ({active_days} days)",
            f"{format_money(analytics.calculate_average_daily_expense(exp)[0])}",
        ],
    ]
    print_table(
        ["Metric", f"Selected ({month})", "All-Time"],
        summary_rows,
        ["l", "r", "r"],
        ["", "", GREEN + BOLD if comp["savings"] >= 0 else RED + BOLD, "", CYAN],
    )

    # Highlight highest expense transaction
    if highest:
        print_section_box(
            "HIGHEST SINGLE EXPENSE TRANSACTION",
            [
                f"ID: {highest['expense_id']}  |  Category: {highest['category']}  |  Date: {highest['date']}",
                f"Description: {highest['description']}",
                f"Amount: {format_money(highest['amount'])}",
            ],
            border_color=YELLOW + BOLD,
        )
    else:
        print_section_box(
            "HIGHEST SINGLE EXPENSE TRANSACTION",
            [f"No expenses recorded in {month}."],
            border_color=YELLOW,
        )

    # Top 3 categories ranked table + bar chart
    print(color_text(f"\nTop 3 Spending Categories ({month})", BOLD + WHITE))
    top_rows = [[f"#{rank}", cat, format_money(amt)] for rank, (cat, amt) in enumerate(top3, start=1)]
    print_table(["Rank", "Category", "Amount"], top_rows, ["c", "l", "r"])

    print_bar_chart(
        f"CHART 1: Top 3 Spending Categories ({month})",
        top3,
        bar_color=RED,
        empty_text=f"No expenses recorded for {month}.",
    )
    print_bar_chart(
        f"CHART 2: Source-wise Income ({month})",
        list(src_totals.items()),
        bar_color=GREEN,
        empty_text=f"No income recorded for {month}.",
    )
    compare_items = []
    if comp["total_income"] > 0 or comp["total_expenses"] > 0:
        compare_items = [
            ("Income", comp["total_income"]),
            ("Expenses", comp["total_expenses"]),
        ]
    print_bar_chart(
        f"CHART 3: Income vs. Expenditure ({month})",
        compare_items,
        bar_color=CYAN,
        empty_text=f"No records for {month}.",
    )


def menu_section_c(data, state):
    """Section C submenu: Financial Analytics & Charts."""
    while True:
        clear_screen()
        month = state["active_month"]
        print_box_header("SECTION C - FINANCIAL ANALYTICS & CHARTS", f"Active Month: {month}")
        print_menu_options([
            ("1", "Full Analytics Dashboard (All Metrics + 3 Bar Charts)"),
            ("2", "Top 3 Spending Categories (Table + Bar Chart)"),
            ("3", "Calculate Total Monthly Expenses (Select Month)"),
            ("4", "Calculate Total Savings (Income - Expenses)"),
            ("5", "Identify Highest Single Expense Transaction"),
            ("6", "Calculate Average Daily Expenses"),
            ("7", "Compare Income vs. Expenditure (Table + Bar Chart)"),
            ("8", "Change Active Month (YYYY-MM)"),
            ("0", "Back to Main Menu"),
        ])

        choice = prompt_input("Choose option")

        if choice == "0":
            break

        elif choice == "1":
            clear_screen()
            show_full_analytics_dashboard(data, month)
            pause()

        elif choice == "2":
            print(color_text(f"\n--- Top 3 Spending Categories ({month}) ---", BOLD + WHITE))
            top3 = analytics.get_top_spending_categories(data["expenses"], 3, month)
            rows = [[f"#{i}", cat, format_money(amt)] for i, (cat, amt) in enumerate(top3, start=1)]
            print_table(["Rank", "Category", "Total Spent"], rows, ["c", "l", "r"])
            print_bar_chart(
                f"Top 3 Categories ({month})",
                top3,
                bar_color=RED,
                empty_text=f"No expenses in {month}.",
            )
            pause()

        elif choice == "3":
            chosen = pick_month(data, month, "Select Month for Expense Total (YYYY-MM)")
            if chosen:
                total = analytics.calculate_total_expenses(data["expenses"], chosen)
                status = exp_mod.check_budget_status(data["expenses"], data["budgets"], chosen)
                lines = [
                    f"Month         : {chosen}",
                    f"Total Expenses: {format_money(total)}",
                ]
                if status["limit"] is not None:
                    lines.append(f"Budget Limit  : {format_money(status['limit'])}")
                    lines.append(f"Status        : {status['status_text']}")
                border_col = RED + BOLD if status["is_exceeded"] else GREEN + BOLD
                print()
                print_section_box("MONTHLY EXPENSE TOTAL", lines, border_color=border_col)
            pause()

        elif choice == "4":
            month_comp = analytics.compare_income_and_expense(data["income"], data["expenses"], month)
            all_comp = analytics.compare_income_and_expense(data["income"], data["expenses"])
            rows = [
                [
                    month,
                    format_money(month_comp["total_income"]),
                    format_money(month_comp["total_expenses"]),
                    format_money(month_comp["savings"]),
                    month_comp["comparison_status"],
                ],
                [
                    "All-Time",
                    format_money(all_comp["total_income"]),
                    format_money(all_comp["total_expenses"]),
                    format_money(all_comp["savings"]),
                    all_comp["comparison_status"],
                ],
            ]
            colors = [
                GREEN + BOLD if month_comp["savings"] >= 0 else RED + BOLD,
                GREEN + BOLD if all_comp["savings"] >= 0 else RED + BOLD,
            ]
            print(color_text("\n--- Total Savings Summary ---", BOLD + WHITE))
            print_table(["Period", "Income", "Expenses", "Savings", "Status"], rows, ["c", "r", "r", "r", "c"], colors)
            pause()

        elif choice == "5":
            print(color_text(f"\n--- Highest Single Expense ({month}) ---", BOLD + WHITE))
            highest_m = analytics.get_highest_expense(data["expenses"], month)
            highest_all = analytics.get_highest_expense(data["expenses"])
            if highest_m:
                print_section_box(
                    f"HIGHEST IN {month}",
                    [
                        f"ID: {highest_m['expense_id']}  |  Category: {highest_m['category']}  |  Date: {highest_m['date']}",
                        f"Description: {highest_m['description']}",
                        f"Amount: {format_money(highest_m['amount'])}",
                    ],
                    border_color=YELLOW + BOLD,
                )
            else:
                print_warning(f"No expenses recorded in {month}.")
            if highest_all:
                print_section_box(
                    "HIGHEST ALL-TIME",
                    [
                        f"ID: {highest_all['expense_id']}  |  Category: {highest_all['category']}  |  Date: {highest_all['date']}",
                        f"Description: {highest_all['description']}",
                        f"Amount: {format_money(highest_all['amount'])}",
                    ],
                    border_color=MAGENTA + BOLD,
                )
            pause()

        elif choice == "6":
            avg_m, days_m = analytics.calculate_average_daily_expense(data["expenses"], month)
            avg_all, days_all = analytics.calculate_average_daily_expense(data["expenses"])
            print(color_text("\n--- Average Daily Expenses ---", BOLD + WHITE))
            rows = [
                [month, format_money(avg_m), str(days_m)],
                ["All-Time", format_money(avg_all), str(days_all)],
            ]
            print_table(["Period", "Average / Active Day", "Active Days"], rows, ["c", "r", "c"])
            print(color_text("  (Safely handles empty data with Rs. 0.00 - no division-by-zero errors.)", DIM + WHITE))
            pause()

        elif choice == "7":
            comp = analytics.compare_income_and_expense(data["income"], data["expenses"], month)
            print(color_text(f"\n--- Income vs. Expenditure ({month}) ---", BOLD + WHITE))
            rows = [
                ["Total Income", format_money(comp["total_income"])],
                ["Total Expenses", format_money(comp["total_expenses"])],
                ["Net Savings", format_money(comp["savings"])],
                ["Savings Rate", f"{comp['savings_rate_pct']:.1f}%"],
                ["Comparison Status", comp["comparison_status"]],
            ]
            status_color = GREEN + BOLD if comp["savings"] >= 0 else RED + BOLD
            print_table(
                ["Item", "Value"],
                rows,
                ["l", "r"],
                [GREEN, RED, status_color, "", status_color],
            )
            chart_items = []
            if comp["total_income"] > 0 or comp["total_expenses"] > 0:
                chart_items = [
                    ("Income", comp["total_income"]),
                    ("Expenses", comp["total_expenses"]),
                ]
            print_bar_chart(
                f"Income vs. Expenditure ({month})",
                chart_items,
                bar_color=CYAN,
                empty_text=f"No financial records for {month}.",
            )
            pause()

        elif choice == "8":
            chosen = pick_month(data, month, "Set Active Month (YYYY-MM)")
            if chosen:
                state["active_month"] = chosen
                print_success(f"Active month changed to {chosen}.")
            pause()

        else:
            print_error("Invalid option. Enter a number from 0 to 8.")
            pause()


# ---------------------------------------------------------------------------
# Section D: Reports & Data Management
# ---------------------------------------------------------------------------

def show_data_file_status(data):
    """Display persistence file paths and current record counts."""
    report_state = "Exported" if os.path.exists(storage.REPORT_FILE) else "Not exported yet"
    rows = [
        ["data/income.csv", "CSV", str(len(data["income"])) + " record(s)"],
        ["data/expenses.json", "JSON", str(len(data["expenses"])) + " record(s)"],
        ["data/users.json", "JSON", str(len(data["users"])) + " user(s)"],
        ["data/budgets.json", "JSON", str(len(data["budgets"])) + " limit(s)"],
        ["reports/budget_report.txt", "Text", report_state],
    ]
    print_table(["File Path", "Format", "Status / Count"], rows, ["l", "c", "l"])


def menu_section_d(data, state):
    """Section D submenu: Reports & Data Management."""
    while True:
        clear_screen()
        month = state["active_month"]
        print_box_header("SECTION D - REPORTS & DATA MANAGEMENT", f"CSV, JSON & .txt Reports | Active Month: {month}")
        print_menu_options([
            ("1", "Preview Monthly Budget Report (On Screen)"),
            ("2", "Export Monthly Budget Report to reports/budget_report.txt"),
            ("3", "Save All Data Now (CSV + JSON)"),
            ("4", "Reload Previously Saved Data from Disk"),
            ("5", "View Data File Status & Record Counts"),
            ("6", "Load Demo Sample Data"),
            ("0", "Back to Main Menu"),
        ])

        choice = prompt_input("Choose option")

        if choice == "0":
            break

        elif choice == "1":
            chosen = pick_month(data, month, "Report Month (YYYY-MM)")
            if chosen:
                active_user = ui_mod.get_active_user(data["users"], data["active_user_id"])
                report_text = analytics.generate_budget_report_text(
                    active_user,
                    data["income"],
                    data["expenses"],
                    data["budgets"],
                    chosen,
                )
                print()
                print(color_text(report_text, WHITE))
            pause()

        elif choice == "2":
            chosen = pick_month(data, month, "Report Month to Export (YYYY-MM)")
            if chosen:
                active_user = ui_mod.get_active_user(data["users"], data["active_user_id"])
                report_text = analytics.generate_budget_report_text(
                    active_user,
                    data["income"],
                    data["expenses"],
                    data["budgets"],
                    chosen,
                )
                try:
                    saved_path = storage.save_text_report(report_text)
                    print_success(f"Report exported to:\n     {saved_path}")
                except OSError as error:
                    print_error(f"Could not save report: {error}")
            pause()

        elif choice == "3":
            try:
                storage.save_all_data(data)
                print_success("All data saved to data/income.csv and JSON files.")
            except OSError as error:
                print_error(f"Save failed: {error}")
            pause()

        elif choice == "4":
            reloaded = storage.load_all_data()
            data.clear()
            data.update(reloaded)
            months = analytics.get_available_months(
                data["income"], data["expenses"], data["budgets"]
            )
            if state["active_month"] not in months and months:
                state["active_month"] = months[0]
            print_success("Reloaded all saved data from disk.")
            show_data_file_status(data)
            pause()

        elif choice == "5":
            print(color_text("\n--- Data File Status ---", BOLD + WHITE))
            show_data_file_status(data)
            pause()

        elif choice == "6":
            handle_load_sample_data(data, state)
            pause()

        else:
            print_error("Invalid option. Enter a number from 0 to 6.")
            pause()


def handle_load_sample_data(data, state):
    """Replace current records with demo sample data after confirmation if non-empty."""
    has_existing = bool(data["users"] or data["income"] or data["expenses"])
    if has_existing:
        if not prompt_yes_no("Replace current data and saved files with demo sample data?"):
            print_warning("Cancelled. Existing data was kept.")
            return
    sample = storage.build_sample_data()
    data.clear()
    data.update(sample)
    storage.save_all_data(data)
    state["active_month"] = "2026-12"
    print_success(
        "Loaded demo sample data! (Month 2026-12 is intentionally over budget to show alerts.)"
    )


# ---------------------------------------------------------------------------
# Main Application Loop
# ---------------------------------------------------------------------------

def run_app(initial_data):
    """Launch the BudgetBuddy color-coded terminal application."""
    enable_ansi_colors()
    data = initial_data
    available = analytics.get_available_months(
        data["income"], data["expenses"], data["budgets"]
    )
    state = {
        "active_month": available[0] if available else datetime.now().strftime("%Y-%m")
    }

    try:
        while True:
            clear_screen()
            print_box_header(
                "BUDGETBUDDY - PERSONAL FINANCE & EXPENSE TRACKER",
                "Terminal Edition  |  Pure Python Standard Library",
            )
            print_status_summary(data, state["active_month"])

            print_menu_options([
                ("1", "Section A - User & Income Management"),
                ("2", "Section B - Expense Management & Budget Limits"),
                ("3", "Section C - Financial Analytics & Charts"),
                ("4", "Section D - Reports & Data Management"),
                ("5", "Quick Demo - Load Sample Data"),
                ("0", "Exit BudgetBuddy"),
            ])

            choice = prompt_input("Select a menu option")

            if choice == "1":
                menu_section_a(data, state)
            elif choice == "2":
                menu_section_b(data, state)
            elif choice == "3":
                menu_section_c(data, state)
            elif choice == "4":
                menu_section_d(data, state)
            elif choice == "5":
                handle_load_sample_data(data, state)
                pause()
            elif choice == "0":
                print(color_text("\nSaving data and exiting BudgetBuddy. Goodbye!\n", CYAN + BOLD))
                storage.save_all_data(data)
                break
            else:
                print_error("Invalid option. Please enter a number from 0 to 5.")
                pause()

    except (KeyboardInterrupt, EOFError):
        print(color_text("\n\nExiting BudgetBuddy cleanly. Goodbye!\n", CYAN + BOLD))
