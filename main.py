"""
main.py - Entry point for BudgetBuddy (Terminal Edition).

Loads any previously saved data from data/ and launches the color-coded CLI app.
Run with:
    python main.py
"""

import cli
import storage


def main():
    """Load saved financial records and start the BudgetBuddy terminal app."""
    saved_data = storage.load_all_data()
    cli.run_app(saved_data)


if __name__ == "__main__":
    main()
