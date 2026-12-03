# Start screen and menu (see Program Flow.md, Step 0)

from config import CSV_FOLDER, INPUT_FOLDER, REPORTS_FOLDER

MENU_CHOICES = ("1", "2", "3")


def show_start_screen():
    """Print the title of the program and the menu."""
    print()
    print("=" * 30)
    print("      CITY TAX CHECKER")
    print("=" * 30)
    print("Compares BSCT (Meldeschein) and Morphe (charges)")
    print("and shows city tax charged for the wrong number of people.")
    print()
    print("1) Start city tax check")
    print("2) Help: which files do I need?")
    print("3) Exit")
    print()


def ask_menu_choice():
    """Return "1", "2" or "3", ask again on any other input."""
    while True:
        choice = input("Your choice: ").strip()
        if choice in MENU_CHOICES:
            return choice
        print("Please enter 1, 2 or 3")


def show_help():
    """Explain which exports are needed and where to put them."""
    print()
    print("You need two exports of the night you want to check:")
    print("  - BSCT:   the guest registrations (Meldescheine) from thisisbasel.ch")
    print("  - Morphe: the daily charges report of the night")
    print()
    print(f"Put the Excel files as BSCT.xlsx and Morphe.xlsx into {INPUT_FOLDER}/.")
    print(f"They are converted to CSV in {CSV_FOLDER}/ when the check starts.")
    print("You can also choose any CSV file (separator ';', UTF-8).")
    print()
    print(f"Saved reports are written to {REPORTS_FOLDER}/.")


def ask_yes_no(question):
    """Return True for yes/y, False for no/n (any case), ask again otherwise."""
    while True:
        answer = input(question).strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please answer yes or no")
