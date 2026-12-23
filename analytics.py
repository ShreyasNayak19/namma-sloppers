"""
analytics.py - Financial analytics calculations and formatted report builder.

Contains plain, beginner-friendly functions that safely handle empty data
(no division-by-zero or ValueError crashes).
"""

from datetime import datetime
from expenses import check_budget_status, get_exceeded_months, get_expenses_for_month
from users_income import calculate_source_wise_income, calculate_total_income, get_income_for_month


def get_available_months(income_list, expense_list, budgets_dict):
    """Return a sorted list (newest first) of all YYYY-MM months in the data."""
    month_set = set()
    current_month = datetime.now().strftime("%Y-%m")
    month_set.add(current_month)

    for record in income_list:
        if len(record["date"]) >= 7:
            month_set.add(record["date"][:7])
    for record in expense_list:
        if len(record["date"]) >= 7:
            month_set.add(record["date"][:7])
    for month_key in budgets_dict.keys():
        if len(month_key) == 7:
            month_set.add(month_key)

    return sorted(month_set, reverse=True)


def calculate_total_expenses(expense_list, month=None):
    """Calculate total expenses across all records, or for a specific YYYY-MM month."""
    records = get_expenses_for_month(expense_list, month) if month else expense_list
    total = 0.0
    for record in records:
        total += float(record["amount"])
    return round(total, 2)


def calculate_total_savings(income_list, expense_list, month=None):
    """Calculate Total Savings = Total Income - Total Expenses."""
    total_income = calculate_total_income(income_list, month)
    total_expenses = calculate_total_expenses(expense_list, month)
    return round(total_income - total_expenses, 2)


def get_category_totals(expense_list, month=None):
    """Return a dictionary of {category: total_amount}, sorted highest first."""
    records = get_expenses_for_month(expense_list, month) if month else expense_list
    totals = {}
    for record in records:
        category = record["category"]
        if category not in totals:
            totals[category] = 0.0
        totals[category] += float(record["amount"])

    sorted_pairs = sorted(totals.items(), key=lambda pair: pair[1], reverse=True)
    result = {}
    for category, amount in sorted_pairs:
        result[category] = round(amount, 2)
    return result


def get_top_spending_categories(expense_list, top_n=3, month=None):
    """Return the top N spending categories as a list of (category, amount) tuples."""
    totals = get_category_totals(expense_list, month)
    pairs = list(totals.items())
    return pairs[:top_n]


def get_highest_expense(expense_list, month=None):
    """Return the single highest expense record dictionary, or None if empty."""
    records = get_expenses_for_month(expense_list, month) if month else expense_list
    if not records:
        return None

    highest = records[0]
    for record in records[1:]:
        if float(record["amount"]) > float(highest["amount"]):
            highest = record
    return highest


def calculate_average_daily_expense(expense_list, month=None):
    """Calculate average spending per unique active day. Returns (avg, day_count)."""
    records = get_expenses_for_month(expense_list, month) if month else expense_list
    if not records:
        return 0.0, 0

    unique_days = set()
    total = 0.0
    for record in records:
        unique_days.add(record["date"])
        total += float(record["amount"])

    day_count = len(unique_days)
    if day_count == 0:
        return 0.0, 0
    return round(total / day_count, 2), day_count


def compare_income_and_expense(income_list, expense_list, month=None):
    """Return side-by-side income, expense, savings, and surplus/deficit status."""
    total_income = calculate_total_income(income_list, month)
    total_expenses = calculate_total_expenses(expense_list, month)
    savings = round(total_income - total_expenses, 2)

    if total_income > 0:
        savings_rate_pct = round((savings / total_income) * 100, 1)
    else:
        savings_rate_pct = 0.0

    if savings > 0:
        comparison_status = "Surplus"
    elif savings < 0:
        comparison_status = "Deficit"
    else:
        comparison_status = "Balanced"

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "savings": savings,
        "savings_rate_pct": savings_rate_pct,
        "comparison_status": comparison_status,
    }


def generate_budget_report_text(active_user, income_list, expense_list, budgets_dict, month_text):
    """Build a formatted, easy-to-read plain-text monthly budget report."""
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    month_income = get_income_for_month(income_list, month_text)
    month_expenses = get_expenses_for_month(expense_list, month_text)
    month_comparison = compare_income_and_expense(income_list, expense_list, month_text)
    all_time_comparison = compare_income_and_expense(income_list, expense_list)
    source_totals = calculate_source_wise_income(income_list, month_text)
    category_totals = get_category_totals(expense_list, month_text)
    top_categories = get_top_spending_categories(expense_list, 3, month_text)
    highest_expense = get_highest_expense(expense_list, month_text)
    avg_daily, active_days = calculate_average_daily_expense(expense_list, month_text)
    budget_status = check_budget_status(expense_list, budgets_dict, month_text)
    exceeded_months = get_exceeded_months(expense_list, budgets_dict)

    lines = []
    divider = "=" * 66
    thin_divider = "-" * 66

    lines.append(divider)
    lines.append("          BUDGETBUDDY - MONTHLY FINANCIAL BUDGET REPORT")
    lines.append(divider)
    lines.append(f"Report Month : {month_text}")
    lines.append(f"Generated On : {generated_at}")
    lines.append("")

    # 1. Active User Details
    lines.append("1. USER DETAILS")
    lines.append(thin_divider)
    if active_user:
        lines.append(f"User ID      : {active_user['user_id']}")
        lines.append(f"Name         : {active_user['name']}")
        lines.append(f"Contact      : {active_user['contact']}")
    else:
        lines.append("No active user registered.")
    lines.append("")

    # 2. Budget Status Summary
    lines.append("2. BUDGET STATUS")
    lines.append(thin_divider)
    if budget_status["limit"] is not None:
        lines.append(f"Monthly Limit: Rs. {budget_status['limit']:,.2f}")
        lines.append(f"Total Spent  : Rs. {budget_status['spent']:,.2f}")
        if budget_status["is_exceeded"]:
            lines.append(f"Exceeded By  : Rs. {budget_status['exceeded_by']:,.2f}")
            lines.append("Status       : ALERT - BUDGET EXCEEDED")
        else:
            lines.append(f"Remaining    : Rs. {budget_status['remaining']:,.2f}")
            lines.append("Status       : SAFE - WITHIN BUDGET")
    else:
        lines.append(f"Monthly Limit: Not set for {month_text}")
        lines.append(f"Total Spent  : Rs. {budget_status['spent']:,.2f}")
        lines.append("Status       : NO LIMIT SET")
    lines.append("")

    # 3. Income Summary
    lines.append(f"3. INCOME SUMMARY ({month_text})")
    lines.append(thin_divider)
    lines.append(f"Total Monthly Income : Rs. {month_comparison['total_income']:,.2f}")
    if source_totals:
        lines.append("Source-wise Breakdown:")
        for source, amount in source_totals.items():
            lines.append(f"  - {source:<22} Rs. {amount:>12,.2f}")
    else:
        lines.append("No income records for this month.")

    if month_income:
        lines.append("")
        lines.append("Income Entries:")
        for item in month_income:
            lines.append(
                f"  {item['income_id']:<8} | {item['date']} | "
                f"{item['source']:<16} | Rs. {item['amount']:>10,.2f}"
            )
    lines.append("")

    # 4. Expense Breakdown
    lines.append(f"4. EXPENSE BREAKDOWN ({month_text})")
    lines.append(thin_divider)
    lines.append(f"Total Monthly Expenses: Rs. {month_comparison['total_expenses']:,.2f}")
    lines.append(
        f"Average Daily Expense : Rs. {avg_daily:,.2f} "
        f"(across {active_days} active day(s))"
    )
    if highest_expense:
        lines.append(
            f"Highest Single Expense: {highest_expense['expense_id']} - "
            f"{highest_expense['category']} ({highest_expense['description']}) "
            f"- Rs. {highest_expense['amount']:,.2f} on {highest_expense['date']}"
        )
    else:
        lines.append("Highest Single Expense: None")

    if top_categories:
        lines.append("Top 3 Spending Categories:")
        for rank, (category, amount) in enumerate(top_categories, start=1):
            lines.append(f"  {rank}. {category:<20} Rs. {amount:>12,.2f}")

    if category_totals:
        lines.append("All Category Totals:")
        for category, amount in category_totals.items():
            lines.append(f"  - {category:<22} Rs. {amount:>12,.2f}")
    else:
        lines.append("No expense records for this month.")

    if month_expenses:
        lines.append("")
        lines.append("Expense Entries:")
        for item in month_expenses:
            lines.append(
                f"  {item['expense_id']:<8} | {item['date']} | "
                f"{item['category']:<14} | Rs. {item['amount']:>10,.2f} | "
                f"{item['description']}"
            )
    lines.append("")

    # 5. Savings & Comparison
    lines.append("5. SAVINGS & INCOME VS EXPENDITURE")
    lines.append(thin_divider)
    lines.append(f"Selected Month ({month_text}):")
    lines.append(f"  Income     : Rs. {month_comparison['total_income']:,.2f}")
    lines.append(f"  Expenses   : Rs. {month_comparison['total_expenses']:,.2f}")
    lines.append(
        f"  Savings    : Rs. {month_comparison['savings']:,.2f} "
        f"({month_comparison['comparison_status']}, "
        f"{month_comparison['savings_rate_pct']:.1f}% of income)"
    )
    lines.append("All-Time Totals:")
    lines.append(f"  Income     : Rs. {all_time_comparison['total_income']:,.2f}")
    lines.append(f"  Expenses   : Rs. {all_time_comparison['total_expenses']:,.2f}")
    lines.append(
        f"  Savings    : Rs. {all_time_comparison['savings']:,.2f} "
        f"({all_time_comparison['comparison_status']})"
    )
    lines.append("")

    # 6. Months Exceeding Budget
    if exceeded_months:
        lines.append("6. BUDGET ALERT HISTORY")
        lines.append(thin_divider)
        for info in exceeded_months:
            lines.append(
                f"  [OVER] {info['month']}: Spent Rs. {info['spent']:,.2f} "
                f"vs Limit Rs. {info['limit']:,.2f} "
                f"(Exceeded by Rs. {info['exceeded_by']:,.2f})"
            )
        lines.append("")

    lines.append(divider)
    lines.append("Generated by BudgetBuddy - PES University UE26CS151A Hackathon")
    lines.append(divider)

    return "\n".join(lines) + "\n"
