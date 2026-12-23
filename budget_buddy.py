# =============================================================================
#  BUDGETBUDDY - PERSONAL FINANCE & EXPENSE TRACKING SYSTEM
#  Single-file Python program with active user linking and full comments.
# =============================================================================

# ================= SECTION A: USER AND INCOME MANAGEMENT =================

# List to store all registered user dictionaries in memory
users = []

# Stores the "id" of the currently logged-in / active user (None if none yet)
active_user = None

# List to store all income record dictionaries (each linked by "user_id")
income = []


# Helper function to check that an active user is selected before continuing
def has_active_user():
    # If no user has been registered or selected yet, warn the user and stop
    if active_user is None:
        print("No active user! Please register (1) or switch user (2) first.")
        return False
    # Otherwise, an active user is set and operations can proceed
    return True


# Helper function to find and return the active user's dictionary (or None)
def get_active_user_details():
    # Look through every registered user to match the active_user ID
    for u in users:
        if u["id"] == active_user:
            return u
    return None


# Helper function returning only the income records belonging to the active user
def get_user_income():
    return [i for i in income if i.get("user_id") == active_user]


# Helper function returning only the expense records belonging to the active user
def get_user_expenses():
    return [e for e in expenses if e.get("user_id") == active_user]


# Function to register a new user and automatically make them the active user
def register_user():
    # Allow updating the global active_user variable
    global active_user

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

    # Make the newly registered user the active user right away
    active_user = uid

    # Confirm registration and show who is now active
    print("User registered and set as active user:", name, f"({uid})")


# Function to display registered users and switch the active user by User ID
def switch_user():
    # Allow updating the global active_user variable
    global active_user

    # Stop if no users exist yet
    if not users:
        print("No users registered yet!")
        return

    # Show all registered users so the caller can pick an ID
    print("Registered Users:")
    for u in users:
        marker = " [ACTIVE]" if u["id"] == active_user else ""
        print(f"  {u['id']} - {u['name']} ({u['contact']}){marker}")

    # Ask which User ID should become active
    uid = input("Enter User ID to switch to: ")

    # Search for a matching User ID
    for u in users:
        if u["id"] == uid:
            # Switch active_user to the chosen ID
            active_user = uid
            print("Active user switched to:", u["name"], f"({uid})")
            return

    # Printed if no user matched the entered ID
    print("User not found!")


# Function to add a new income entry linked to the active user
def add_income():
    # Make sure there is an active user to link this income to
    if not has_active_user():
        return

    # Ask for a unique ID for this income entry
    iid = input("Enter Income ID: ")
    # Ask where the income came from (e.g., Salary, Freelance)
    source = input("Enter Income Source: ")
    # Ask for the income date (recommended format: YYYY-MM-DD)
    date = input("Enter Date: ")
    # Ask for the amount and convert the input text to a decimal number (float)
    amount = float(input("Enter Amount: "))

    # Create a dictionary tagged with the active user's ID and append it
    income.append({
        "user_id": active_user,
        "id": iid,
        "source": source,
        "date": date,
        "amount": amount
    })

    # Confirm that the income entry was added for the active user
    print("Income added successfully for user:", active_user)


# Function to print only the active user's income records
def display_income():
    # Require an active user
    if not has_active_user():
        return

    # Get only income records linked to active_user
    user_inc = get_user_income()

    # Tell the user if they have no records yet
    if not user_inc:
        print("No income records for user:", active_user)
        return

    # Loop through and print each income dictionary for the active user
    for i in user_inc:
        print(i)


# Function to update an existing income record belonging to the active user
def update_income():
    # Require an active user
    if not has_active_user():
        return

    # Ask which Income ID should be updated
    iid = input("Enter Income ID: ")

    # Search through every income record in the list
    for i in income:
        # Only match records owned by the active user with the entered ID
        if i.get("user_id") == active_user and i["id"] == iid:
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

    # If the loop finishes without finding a matching record for this user
    print("Income not found for active user!")


# Function to calculate and print the active user's total income
def total_income():
    # Require an active user
    if not has_active_user():
        return

    # Start a running total at 0
    total = 0

    # Loop through only the active user's income records
    for i in get_user_income():
        # Add the current record's amount to the running total
        total += i["amount"]

    # Display the final total income for the active user
    print(f"Total Income ({active_user}):", total)


# Function to group the active user's income amounts by source
def source_wise_income():
    # Require an active user
    if not has_active_user():
        return

    # Empty dictionary that will map {source_name: total_amount}
    result = {}

    # Loop through only the active user's income records
    for i in get_user_income():
        # Get the source name from the current record
        source = i["source"]
        # Add this amount to the existing source total (defaulting to 0 if new)
        result[source] = result.get(source, 0) + i["amount"]

    # If nothing was found, tell the user
    if not result:
        print("No income records for user:", active_user)
        return

    # Loop through each (source, total_amount) pair and print it
    for source, amount in result.items():
        print(source, ":", amount)


# ================= SECTION B: EXPENSE MANAGEMENT =================

# List to store all expense record dictionaries (each linked by "user_id")
expenses = []

# Nested dictionary storing budgets per user: {"U1": {"2026-12": 10000.0}}
budgets = {}


# Function to add a new expense entry linked to the active user
def add_expense():
    # Require an active user
    if not has_active_user():
        return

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

    # Build a dictionary tagged with active_user and append it to expenses
    expenses.append({
        "user_id": active_user,
        "id": eid,
        "category": category,
        "description": description,
        "date": date,
        "amount": amount
    })

    # Confirm that the expense was added for the active user
    print("Expense added successfully for user:", active_user)


# Function to print only the active user's expense records
def display_expenses():
    # Require an active user
    if not has_active_user():
        return

    # Get only expenses belonging to active_user
    user_exp = get_user_expenses()

    # Tell the user if no expenses exist for them yet
    if not user_exp:
        print("No expenses found for user:", active_user)
        return

    # Loop through and print each matching expense dictionary
    for e in user_exp:
        print(e)


# Function to search the active user's expenses by ID or Category
def search_expense():
    # Require an active user
    if not has_active_user():
        return

    # Ask for the search keyword and convert it to lowercase for easy matching
    key = input("Enter Expense ID or Category: ").lower()
    # Track whether at least one matching expense was found
    found = False

    # Check only the active user's expenses
    for e in get_user_expenses():
        # Match if either the ID or category equals the keyword (both lowercase)
        if e["id"].lower() == key or e["category"].lower() == key:
            # Print each matching expense record
            print(e)
            found = True

    # Let the user know if nothing matched
    if not found:
        print("No matching expenses found for active user!")


# Function to update an existing expense owned by the active user
def update_expense():
    # Require an active user
    if not has_active_user():
        return

    # Ask which Expense ID should be updated
    eid = input("Enter Expense ID: ")

    # Search through every expense record
    for e in expenses:
        # Only update if it belongs to the active user AND matches the ID
        if e.get("user_id") == active_user and e["id"] == eid:
            # Replace each field with the new input from the user
            e["category"] = input("Enter new category: ")
            e["description"] = input("Enter new description: ")
            e["date"] = input("Enter new date: ")
            e["amount"] = float(input("Enter new amount: "))

            # Confirm the update succeeded
            print("Expense updated!")
            # Exit the function early because we found the record
            return

    # Printed only if no matching record was found for the active user
    print("Expense not found for active user!")


# Function to delete an existing expense owned by the active user
def delete_expense():
    # Require an active user
    if not has_active_user():
        return

    # Ask which Expense ID should be removed
    eid = input("Enter Expense ID: ")

    # Search through every expense record
    for e in expenses:
        # Only delete if it belongs to the active user AND matches the ID
        if e.get("user_id") == active_user and e["id"] == eid:
            # Remove this dictionary from the expenses list
            expenses.remove(e)
            # Confirm deletion
            print("Expense deleted!")
            # Exit immediately after removing to avoid skipping items in loop
            return

    # Printed only if no matching record was found for the active user
    print("Expense not found for active user!")


# Function to save a spending limit for the active user and chosen month
def set_budget():
    # Require an active user
    if not has_active_user():
        return

    # Ask which month to set the limit for
    month = input("Enter Month (YYYY-MM): ")
    # Ask for the budget limit amount and convert it to float
    limit = float(input("Enter Monthly Budget: "))

    # Create a nested budget dictionary for this user if it does not exist yet
    if active_user not in budgets:
        budgets[active_user] = {}

    # Store or overwrite the limit under budgets[active_user][month]
    budgets[active_user][month] = limit
    # Confirm the budget was saved in memory
    print(f"Budget set for {active_user} ({month}):", limit)


# Function to compare the active user's monthly expenses against their limit
def check_budget():
    # Require an active user
    if not has_active_user():
        return

    # Ask which month to check
    month = input("Enter Month (YYYY-MM): ")

    # Start monthly expense total at 0
    total = 0

    # Loop through only the active user's expenses
    for e in get_user_expenses():
        # Slice the first 7 characters of "YYYY-MM-DD" to get "YYYY-MM"
        if e["date"][:7] == month:
            # Add expenses that belong to the chosen month
            total += e["amount"]

    # Retrieve this user's budgets dictionary (empty dict if none set yet)
    user_budgets = budgets.get(active_user, {})

    # Only compare if this user previously set a budget for that month
    if month in user_budgets:
        # Show the saved limit and actual spending
        print("Budget:", user_budgets[month])
        print("Expenses:", total)

        # Warn if spending is strictly higher than the limit
        if total > user_budgets[month]:
            print("WARNING! Budget exceeded!")
        else:
            print("Within budget!")
    else:
        # Tell the user no limit exists yet for that month
        print("Budget not set for active user!")


# ================= SECTION C: FINANCIAL ANALYTICS =================

# Function to find and print the active user's top 3 spending categories
def top_3_categories():
    # Require an active user
    if not has_active_user():
        return

    # Dictionary to collect total spending per category
    result = {}

    # Loop through only the active user's expenses
    for e in get_user_expenses():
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
    print(f"Top 3 Spending Categories ({active_user}):")

    # Take only the first 3 items using slicing [:3] and print each
    for category, amount in sorted_categories[:3]:
        print(category, ":", amount)


# Function to calculate total expenses for the active user in one month
def total_monthly_expenses():
    # Require an active user
    if not has_active_user():
        return

    # Ask which month to sum
    month = input("Enter Month (YYYY-MM): ")
    # Start running total at 0
    total = 0

    # Loop through only the active user's expenses
    for e in get_user_expenses():
        # Check if the expense date starts with the chosen YYYY-MM
        if e["date"][:7] == month:
            # Add matching expense amount to total
            total += e["amount"]

    # Print the monthly expense total
    print(f"Total Monthly Expenses ({active_user}, {month}):", total)


# Function to calculate net savings for the active user
def total_savings():
    # Require an active user
    if not has_active_user():
        return

    # Sum income and expense amounts for the active user only
    total_in = sum(i["amount"] for i in get_user_income())
    total_out = sum(e["amount"] for e in get_user_expenses())

    # Subtract expenses from income to get savings
    savings = total_in - total_out

    # Display the net savings
    print(f"Total Savings ({active_user}):", savings)


# Function to find and display the active user's highest expense record
def highest_expense():
    # Require an active user
    if not has_active_user():
        return

    # Get only the active user's expenses
    user_exp = get_user_expenses()

    # Guard against calling max() on an empty list (which would crash)
    if not user_exp:
        print("No expenses recorded for active user!")
        return

    # Find the expense dictionary with the largest "amount" value
    highest = max(user_exp, key=lambda e: e["amount"])

    # Print the highest expense record
    print("Highest Expense:")
    print(highest)


# Function to calculate average daily spending for the active user
def average_daily_expenses():
    # Require an active user
    if not has_active_user():
        return

    # Get only the active user's expenses
    user_exp = get_user_expenses()

    # Guard against dividing by zero when no expenses exist
    if not user_exp:
        print("No expenses recorded for active user!")
        return

    # Dictionary mapping each date string to total spending on that date
    daily = {}

    # Loop through the active user's expenses and sum them by date
    for e in user_exp:
        date = e["date"]
        daily[date] = daily.get(date, 0) + e["amount"]

    # Average = total of all daily sums divided by number of unique days
    average = sum(daily.values()) / len(daily)

    # Display the calculated average daily expense
    print(f"Average Daily Expenses ({active_user}):", average)


# Function to compare total income and total expenses for the active user
def compare_income_expenses():
    # Require an active user
    if not has_active_user():
        return

    # Calculate totals across only the active user's records
    total_in = sum(i["amount"] for i in get_user_income())
    total_out = sum(e["amount"] for e in get_user_expenses())

    # Display both totals
    print(f"Total Income ({active_user}):", total_in)
    print(f"Total Expenses ({active_user}):", total_out)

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


# Function to save all users' income records into income.csv
def save_income():
    # Open income.csv in write mode ("w"); newline="" prevents blank lines on Windows
    with open("income.csv", "w", newline="") as f:
        # Define CSV columns including user_id so each row stays linked to its owner
        fields = ["user_id", "id", "source", "date", "amount"]

        # Create a DictWriter that turns dictionaries into CSV rows
        writer = csv.DictWriter(f, fieldnames=fields)
        # Write the header row (user_id,id,source,date,amount)
        writer.writeheader()
        # Write every income dictionary as a row in the CSV file
        writer.writerows(income)

    # Confirm income was saved
    print("Income saved in CSV!")


# Function to save all users' expense records into expenses.json
def save_expenses():
    # Open expenses.json in write mode
    with open("expenses.json", "w") as f:
        # Convert the expenses list into nicely indented JSON text (4 spaces)
        json.dump(expenses, f, indent=4)

    # Confirm expenses were saved
    print("Expenses saved in JSON!")


# Function to load previously saved records from CSV and JSON files into memory
def load_records():
    # Use global variables so assignments update the shared collections above
    global income, expenses, budgets, users, active_user

    # Load income from income.csv only if the file already exists
    if os.path.exists("income.csv"):
        with open("income.csv", "r", newline="") as f:
            # Read all CSV rows as a list of dictionaries
            income = list(csv.DictReader(f))

            # CSV stores everything as text, so convert each amount back to float
            for i in income:
                i["amount"] = float(i["amount"])

    # Load expenses from expenses.json if the file exists
    if os.path.exists("expenses.json"):
        with open("expenses.json", "r") as f:
            expenses = json.load(f)

    # Load users and active_user from users.json (handles both new dict & old list format)
    if os.path.exists("users.json"):
        with open("users.json", "r") as f:
            loaded_users = json.load(f)
            if isinstance(loaded_users, dict):
                users = loaded_users.get("users", [])
                active_user = loaded_users.get("active_user")
            elif isinstance(loaded_users, list):
                users = loaded_users
                active_user = users[0]["id"] if users else None

    # Load monthly budgets from budgets.json if the file exists
    if os.path.exists("budgets.json"):
        with open("budgets.json", "r") as f:
            budgets = json.load(f)

    # Confirm loading step finished
    print("Previous records loaded!")


# Function to save all four data files (income, expenses, users+active_user, budgets)
def save_all_records():
    # Save income.csv
    save_income()
    # Save expenses.json
    save_expenses()

    # Save both the active user ID and the users list in users.json
    with open("users.json", "w") as f:
        json.dump({
            "active_user": active_user,
            "users": users
        }, f, indent=4)

    # Save nested per-user budgets dictionary to budgets.json
    with open("budgets.json", "w") as f:
        json.dump(budgets, f, indent=4)


# Function to build, print, and save a monthly budget report for the active user
def generate_monthly_report():
    # Require an active user
    if not has_active_user():
        return

    # Ask which month to generate the report for
    month = input("Enter Month (YYYY-MM): ")

    # Get active user details for the report header
    user_info = get_active_user_details()
    user_name = user_info["name"] if user_info else "Unknown"
    user_contact = user_info["contact"] if user_info else "Unknown"

    # Sum only the active user's income entries for the chosen YYYY-MM
    total_in = sum(
        i["amount"] for i in get_user_income()
        if i["date"][:7] == month
    )

    # Sum only the active user's expense entries for the chosen YYYY-MM
    total_out = sum(
        e["amount"] for e in get_user_expenses()
        if e["date"][:7] == month
    )

    # Compute monthly savings
    savings = total_in - total_out

    # Get the budget limit for the active user and month (0 if not set)
    user_budgets = budgets.get(active_user, {})
    limit = user_budgets.get(month, 0)

    # Decide the budget status text based on limit vs. spending
    if month not in user_budgets:
        status = "Budget not set"
    elif total_out > limit:
        status = "Budget exceeded"
    else:
        status = "Within budget"

    # Build the multi-line formatted report string using an f-string
    report = f"""
    BUDGETBUDDY MONTHLY REPORT

    User ID: {active_user}
    Name: {user_name}
    Contact: {user_contact}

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

# Entry-point function that loads saved data and shows the 23-option menu
def main():
    # Automatically load saved CSV/JSON records when the program starts
    load_records()

    # Keep showing the menu repeatedly until the user chooses Exit (23)
    while True:
        # Show who is currently active right at the top of the menu
        current = get_active_user_details()
        if current:
            active_label = f"{current['name']} ({current['id']})"
        else:
            active_label = "None"

        # Print the numbered menu options
        print("\n===== BUDGETBUDDY =====")
        print("Active User:", active_label)
        print("1. Register User")
        print("2. Switch Active User")
        print("3. Add Income")
        print("4. Display Income")
        print("5. Update Income")
        print("6. Total Income")
        print("7. Source-wise Income")
        print("8. Add Expense")
        print("9. Display Expenses")
        print("10. Search Expense")
        print("11. Update Expense")
        print("12. Delete Expense")
        print("13. Set Budget")
        print("14. Check Budget")
        print("15. Top 3 Categories")
        print("16. Monthly Expenses")
        print("17. Total Savings")
        print("18. Highest Expense")
        print("19. Average Daily Expenses")
        print("20. Compare Income and Expenses")
        print("21. Generate Monthly Report")
        print("22. Save Records")
        print("23. Exit")

        # Read the user's menu selection as a string
        choice = input("Enter your choice: ")

        # Call the matching function based on the chosen menu number
        if choice == "1":
            register_user()
        elif choice == "2":
            switch_user()
        elif choice == "3":
            add_income()
        elif choice == "4":
            display_income()
        elif choice == "5":
            update_income()
        elif choice == "6":
            total_income()
        elif choice == "7":
            source_wise_income()
        elif choice == "8":
            add_expense()
        elif choice == "9":
            display_expenses()
        elif choice == "10":
            search_expense()
        elif choice == "11":
            update_expense()
        elif choice == "12":
            delete_expense()
        elif choice == "13":
            set_budget()
        elif choice == "14":
            check_budget()
        elif choice == "15":
            top_3_categories()
        elif choice == "16":
            total_monthly_expenses()
        elif choice == "17":
            total_savings()
        elif choice == "18":
            highest_expense()
        elif choice == "19":
            average_daily_expenses()
        elif choice == "20":
            compare_income_expenses()
        elif choice == "21":
            generate_monthly_report()
        elif choice == "22":
            save_all_records()
        elif choice == "23":
            # Save everything before leaving the program
            save_all_records()
            print("Thank you for using BudgetBuddy!")
            # Break out of the while True loop to end the program
            break
        else:
            # Handle any input other than "1" through "23"
            print("Invalid choice!")


# Run main() only when this script is executed directly (not when imported)
if __name__ == "__main__":
    main()
