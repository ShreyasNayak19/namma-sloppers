# =============================================================================
#  BUDGETBUDDY - PERSONAL FINANCE & EXPENSE TRACKING SYSTEM
#  Single-file Python program with comments explaining every small part.
# =============================================================================

# ================= SECTION A: USER AND INCOME MANAGEMENT =================

# List to store all registered user dictionaries in memory
users = []

# List to store all income record dictionaries in memory
income = []


# Function to register a new user and add them to the users list
def register_user():
    # Ask the user for their unique ID
    uid = input("Enter User ID: ")
    # Ask the user for their name
    name = input("Enter Name: ")
    # Ask the user for their phone/contact number
    contact = input("Enter Contact Number: ")

    # Store the user's details as a dictionary and append it to the users list
    users.append({
        "id": uid,
        "name": name,
        "contact": contact
    })

    # Confirm that registration worked
    print("User registered successfully!")


# Function to add a new income entry to the income list
def add_income():
    # Ask for a unique ID for this income entry
    iid = input("Enter Income ID: ")
    # Ask where the income came from (e.g., Salary, Freelance)
    source = input("Enter Income Source: ")
    # Ask for the income date (recommended format: YYYY-MM-DD)
    date = input("Enter Date: ")
    # Ask for the amount and convert the input text to a decimal number (float)
    amount = float(input("Enter Amount: "))

    # Create a dictionary for this income record and add it to the income list
    income.append({
        "id": iid,
        "source": source,
        "date": date,
        "amount": amount
    })

    # Confirm that the income entry was added
    print("Income added successfully!")


# Function to print every income dictionary stored in the income list
def display_income():
    # Loop through each income record one by one
    for i in income:
        # Print the current income record dictionary
        print(i)


# Function to update an existing income record using its Income ID
def update_income():
    # Ask which Income ID should be updated
    iid = input("Enter Income ID: ")

    # Search through every income record in the list
    for i in income:
        # Check if the current record's ID matches the entered ID
        if i["id"] == iid:
            # Overwrite the source with the new value from the user
            i["source"] = input("Enter new source: ")
            # Overwrite the date with the new value from the user
            i["date"] = input("Enter new date: ")
            # Overwrite the amount after converting input text to float
            i["amount"] = float(input("Enter new amount: "))
            # Confirm the update succeeded
            print("Income updated!")
            # Stop searching since we already found and updated the record
            return

    # If the loop finishes without finding a matching ID, tell the user
    print("Income not found!")


# Function to calculate and print the sum of all income amounts
def total_income():
    # Start a running total at 0
    total = 0

    # Loop through each income record
    for i in income:
        # Add the current record's amount to the running total
        total += i["amount"]

    # Display the final total income
    print("Total Income:", total)


# Function to group income amounts by their source and print each total
def source_wise_income():
    # Empty dictionary that will map {source_name: total_amount}
    result = {}

    # Loop through every income record
    for i in income:
        # Get the source name from the current record
        source = i["source"]
        # Add this amount to the existing source total (defaulting to 0 if new)
        result[source] = result.get(source, 0) + i["amount"]

    # Loop through each (source, total_amount) pair and print it
    for source, amount in result.items():
        print(source, ":", amount)


# ================= SECTION B: EXPENSE MANAGEMENT =================

# List to store all expense record dictionaries in memory
expenses = []

# Dictionary to store monthly budget limits as {"YYYY-MM": limit_amount}
budgets = {}


# Function to add a new expense entry to the expenses list
def add_expense():
    # Ask for a unique ID for this expense
    eid = input("Enter Expense ID: ")
    # Ask for the expense category (e.g., Food, Rent, Transport)
    category = input("Enter Category: ")
    # Ask for a short description of what was bought/paid
    description = input("Enter Description: ")
    # Ask for the date in YYYY-MM-DD format so monthly slicing [:7] works
    date = input("Enter Date (YYYY-MM-DD): ")
    # Ask for the amount and convert the text to a float number
    amount = float(input("Enter Amount: "))

    # Build a dictionary for the expense and append it to the expenses list
    expenses.append({
        "id": eid,
        "category": category,
        "description": description,
        "date": date,
        "amount": amount
    })

    # Confirm that the expense was added
    print("Expense added successfully!")


# Function to print every expense dictionary stored in the expenses list
def display_expenses():
    # Loop through each expense record one by one
    for e in expenses:
        # Print the current expense record dictionary
        print(e)


# Function to search expenses by Expense ID or Category (case-insensitive)
def search_expense():
    # Ask for the search keyword and convert it to lowercase for easy matching
    key = input("Enter Expense ID or Category: ").lower()

    # Check every expense in the list
    for e in expenses:
        # Match if either the ID or category equals the keyword (both lowercase)
        if e["id"].lower() == key or e["category"].lower() == key:
            # Print each matching expense record
            print(e)


# Function to update an existing expense record using its Expense ID
def update_expense():
    # Ask which Expense ID should be updated
    eid = input("Enter Expense ID: ")

    # Search through every expense record
    for e in expenses:
        # Check if this record's ID matches the entered ID
        if e["id"] == eid:
            # Replace each field with the new input from the user
            e["category"] = input("Enter new category: ")
            e["description"] = input("Enter new description: ")
            e["date"] = input("Enter new date: ")
            e["amount"] = float(input("Enter new amount: "))

            # Confirm the update succeeded
            print("Expense updated!")
            # Exit the function early because we found the record
            return

    # Printed only if no matching Expense ID was found
    print("Expense not found!")


# Function to delete an existing expense record using its Expense ID
def delete_expense():
    # Ask which Expense ID should be removed
    eid = input("Enter Expense ID: ")

    # Search through every expense record
    for e in expenses:
        # Check if this record's ID matches
        if e["id"] == eid:
            # Remove this dictionary from the expenses list
            expenses.remove(e)
            # Confirm deletion
            print("Expense deleted!")
            # Exit immediately after removing to avoid skipping items in loop
            return

    # Printed only if no matching Expense ID was found
    print("Expense not found!")


# Function to save a spending limit for a chosen month (YYYY-MM)
def set_budget():
    # Ask which month to set the limit for
    month = input("Enter Month (YYYY-MM): ")
    # Ask for the budget limit amount and convert it to float
    limit = float(input("Enter Monthly Budget: "))

    # Store or overwrite the limit in the budgets dictionary under that month
    budgets[month] = limit
    # Confirm the budget was saved in memory
    print("Budget set successfully!")


# Function to compare a month's total expenses against its budget limit
def check_budget():
    # Ask which month to check
    month = input("Enter Month (YYYY-MM): ")

    # Start monthly expense total at 0
    total = 0

    # Loop through all expenses
    for e in expenses:
        # Slice the first 7 characters of "YYYY-MM-DD" to get "YYYY-MM"
        if e["date"][:7] == month:
            # Add expenses that belong to the chosen month
            total += e["amount"]

    # Only compare if the user previously set a budget for that month
    if month in budgets:
        # Show the saved limit and actual spending
        print("Budget:", budgets[month])
        print("Expenses:", total)

        # Warn if spending is strictly higher than the limit
        if total > budgets[month]:
            print("WARNING! Budget exceeded!")
        else:
            print("Within budget!")
    else:
        # Tell the user no limit exists yet for that month
        print("Budget not set!")


# ================= SECTION C: FINANCIAL ANALYTICS =================

# Function to find and print the top 3 categories with the highest spending
def top_3_categories():
    # Dictionary to collect total spending per category
    result = {}

    # Loop through all expenses to sum amounts by category
    for e in expenses:
        # Extract the category name
        category = e["category"]
        # Add amount to that category's running total (start at 0 if new)
        result[category] = result.get(category, 0) + e["amount"]

    # Sort (category, total) pairs by total amount (x[1]), highest first
    sorted_categories = sorted(
        result.items(),
        key=lambda x: x[1],
        reverse=True
    )

    # Print header line
    print("Top 3 Spending Categories:")

    # Take only the first 3 items using slicing [:3] and print each
    for category, amount in sorted_categories[:3]:
        print(category, ":", amount)


# Function to calculate total expenses for one chosen month (YYYY-MM)
def total_monthly_expenses():
    # Ask which month to sum
    month = input("Enter Month (YYYY-MM): ")
    # Start running total at 0
    total = 0

    # Loop through every expense
    for e in expenses:
        # Check if the expense date starts with the chosen YYYY-MM
        if e["date"][:7] == month:
            # Add matching expense amount to total
            total += e["amount"]

    # Print the monthly expense total
    print("Total Monthly Expenses:", total)


# Function to calculate net savings (Total Income minus Total Expenses)
def total_savings():
    # Sum the "amount" field across all income records
    total_in = sum(i["amount"] for i in income)
    # Sum the "amount" field across all expense records
    total_out = sum(e["amount"] for e in expenses)

    # Subtract expenses from income to get savings
    savings = total_in - total_out

    # Display the net savings
    print("Total Savings:", savings)


# Function to find and display the single highest expense record
def highest_expense():
    # Guard against calling max() on an empty list (which would crash)
    if not expenses:
        print("No expenses recorded!")
        return

    # Find the expense dictionary with the largest "amount" value
    highest = max(expenses, key=lambda e: e["amount"])

    # Print the highest expense record
    print("Highest Expense:")
    print(highest)


# Function to calculate the average spending per unique day with expenses
def average_daily_expenses():
    # Guard against dividing by zero when no expenses exist
    if not expenses:
        print("No expenses recorded!")
        return

    # Dictionary mapping each date string to total spending on that date
    daily = {}

    # Loop through all expenses and sum them by date
    for e in expenses:
        date = e["date"]
        daily[date] = daily.get(date, 0) + e["amount"]

    # Average = total of all daily sums divided by number of unique days
    average = sum(daily.values()) / len(daily)

    # Display the calculated average daily expense
    print("Average Daily Expenses:", average)


# Function to compare total income and total expenses side-by-side
def compare_income_expenses():
    # Calculate total income across all records
    total_in = sum(i["amount"] for i in income)
    # Calculate total expenses across all records
    total_out = sum(e["amount"] for e in expenses)

    # Display both totals
    print("Total Income:", total_in)
    print("Total Expenses:", total_out)

    # Report whether income exceeds expenses, vice versa, or they are equal
    if total_in > total_out:
        print("Income is greater than expenses.")
    elif total_out > total_in:
        print("Expenses are greater than income.")
    else:
        print("Income and expenses are equal.")

    # Print the difference as savings
    print("Savings:", total_in - total_out)


# ================= SECTION D: REPORTS AND DATA MANAGEMENT =================

# Built-in modules for CSV files, JSON files, and checking if files exist
# (Note: by Python convention, imports are normally placed at the top of the file)
import csv
import json
import os


# Function to save the income list into income.csv
def save_income():
    # Open income.csv in write mode ("w"); newline="" prevents blank lines on Windows
    with open("income.csv", "w", newline="") as f:
        # Define the CSV column headers matching the dictionary keys
        fields = ["id", "source", "date", "amount"]

        # Create a DictWriter that turns dictionaries into CSV rows
        writer = csv.DictWriter(f, fieldnames=fields)
        # Write the header row (id,source,date,amount)
        writer.writeheader()
        # Write every income dictionary as a row in the CSV file
        writer.writerows(income)

    # Confirm income was saved
    print("Income saved in CSV!")


# Function to save the expenses list into expenses.json
def save_expenses():
    # Open expenses.json in write mode
    with open("expenses.json", "w") as f:
        # Convert the expenses list into nicely indented JSON text (4 spaces)
        json.dump(expenses, f, indent=4)

    # Confirm expenses were saved
    print("Expenses saved in JSON!")


# Function to load previously saved records from CSV and JSON files into memory
def load_records():
    # Use global variables so assignments update the shared lists/dicts above
    global income, expenses, budgets, users

    # Load income from income.csv only if the file already exists
    if os.path.exists("income.csv"):
        with open("income.csv", "r") as f:
            # Read all CSV rows as a list of dictionaries
            income = list(csv.DictReader(f))

            # CSV stores everything as text, so convert each amount back to float
            for i in income:
                i["amount"] = float(i["amount"])

    # Load expenses from expenses.json if the file exists
    if os.path.exists("expenses.json"):
        with open("expenses.json", "r") as f:
            expenses = json.load(f)

    # Load users from users.json if the file exists
    if os.path.exists("users.json"):
        with open("users.json", "r") as f:
            users = json.load(f)

    # Load monthly budgets from budgets.json if the file exists
    if os.path.exists("budgets.json"):
        with open("budgets.json", "r") as f:
            budgets = json.load(f)

    # Confirm loading step finished
    print("Previous records loaded!")


# Function to save all four data structures (income, expenses, users, budgets)
def save_all_records():
    # Save income.csv
    save_income()
    # Save expenses.json
    save_expenses()

    # Save users list to users.json with readable indentation
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)

    # Save budgets dictionary to budgets.json with readable indentation
    with open("budgets.json", "w") as f:
        json.dump(budgets, f, indent=4)


# Function to build, print, and save a monthly budget report to monthly_report.txt
def generate_monthly_report():
    # Ask which month to generate the report for
    month = input("Enter Month (YYYY-MM): ")

    # Sum income entries whose date starts with the chosen YYYY-MM
    total_in = sum(
        i["amount"] for i in income
        if i["date"][:7] == month
    )

    # Sum expense entries whose date starts with the chosen YYYY-MM
    total_out = sum(
        e["amount"] for e in expenses
        if e["date"][:7] == month
    )

    # Compute monthly savings
    savings = total_in - total_out

    # Get the budget limit for that month (returns 0 if no limit is set)
    limit = budgets.get(month, 0)

    # Decide the budget status text based on limit vs. spending
    if limit == 0:
        status = "Budget not set"
    elif total_out > limit:
        status = "Budget exceeded"
    else:
        status = "Within budget"

    # Build the multi-line formatted report string using an f-string
    report = f"""
    BUDGETBUDDY MONTHLY REPORT

    Month: {month}

    Total Income: {total_in}
    Total Expenses: {total_out}
    Total Savings: {savings}

    Monthly Budget: {limit}
    Budget Status: {status}
    """

    # Display the report in the terminal
    print(report)

    # Write the same report text into monthly_report.txt
    with open("monthly_report.txt", "w") as f:
        f.write(report)

    # Confirm the text report file was created/updated
    print("Monthly report generated!")


# ================= MAIN MENU LOOP =================

# Entry-point function that loads saved data and shows the 22-option menu
def main():
    # Automatically load saved CSV/JSON records when the program starts
    load_records()

    # Keep showing the menu repeatedly until the user chooses Exit (22)
    while True:
        # Print the numbered menu options
        print("\n===== BUDGETBUDDY =====")
        print("1. Register User")
        print("2. Add Income")
        print("3. Display Income")
        print("4. Update Income")
        print("5. Total Income")
        print("6. Source-wise Income")
        print("7. Add Expense")
        print("8. Display Expenses")
        print("9. Search Expense")
        print("10. Update Expense")
        print("11. Delete Expense")
        print("12. Set Budget")
        print("13. Check Budget")
        print("14. Top 3 Categories")
        print("15. Monthly Expenses")
        print("16. Total Savings")
        print("17. Highest Expense")
        print("18. Average Daily Expenses")
        print("19. Compare Income and Expenses")
        print("20. Generate Monthly Report")
        print("21. Save Records")
        print("22. Exit")

        # Read the user's menu selection as a string
        choice = input("Enter your choice: ")

        # Call the matching function based on the chosen menu number
        if choice == "1":
            register_user()
        elif choice == "2":
            add_income()
        elif choice == "3":
            display_income()
        elif choice == "4":
            update_income()
        elif choice == "5":
            total_income()
        elif choice == "6":
            source_wise_income()
        elif choice == "7":
            add_expense()
        elif choice == "8":
            display_expenses()
        elif choice == "9":
            search_expense()
        elif choice == "10":
            update_expense()
        elif choice == "11":
            delete_expense()
        elif choice == "12":
            set_budget()
        elif choice == "13":
            check_budget()
        elif choice == "14":
            top_3_categories()
        elif choice == "15":
            total_monthly_expenses()
        elif choice == "16":
            total_savings()
        elif choice == "17":
            highest_expense()
        elif choice == "18":
            average_daily_expenses()
        elif choice == "19":
            compare_income_expenses()
        elif choice == "20":
            generate_monthly_report()
        elif choice == "21":
            save_all_records()
        elif choice == "22":
            # Save everything before leaving the program
            save_all_records()
            print("Thank you for using BudgetBuddy!")
            # Break out of the while True loop to end the program
            break
        else:
            # Handle any input other than "1" through "22"
            print("Invalid choice!")


# Run main() only when this script is executed directly (not when imported)
if __name__ == "__main__":
    main()
