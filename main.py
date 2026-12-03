# Starts the program: shows the menu and runs every step of the check in order
# (see Program Flow.md). Start it from the project folder with: python main.py

from input_data.convert_excel import convert_exports
from input_data.load_files import load_both_lists
from input_data.select_night import ask_check_night, keep_guests_staying
from input_data.validate_data import validate_guests, validate_invoices
from output.save_report import save_report
from output.show_report import show_report
from processing.compare_tax import compare_all_rooms
from processing.match_guests import merge_invoices_per_room
from start_screen import ask_menu_choice, show_help, show_start_screen


def run_check():
    """Run the city tax check from loading the lists to saving the report."""
    # New Excel exports in data/input are converted to CSV first
    convert_exports()

    bsct, morphe = load_both_lists()
    valid_guests, guest_flags = validate_guests(bsct)
    valid_invoices, invoice_flags = validate_invoices(morphe)
    print(f"BSCT: {len(valid_guests)} rows ok, {len(guest_flags)} rows flagged")
    print(f"Morphe: {len(valid_invoices)} rows ok, {len(invoice_flags)} rows flagged")

    night = ask_check_night(valid_guests)
    guests = keep_guests_staying(valid_guests, night)
    print(f"Checking the night of {night:%d.%m.%Y}: {len(guests)} guests staying")

    rooms = merge_invoices_per_room(valid_invoices)
    results = compare_all_rooms(rooms, guests)

    # One night is checked, so the report gets the results of this night only
    differences = show_report({night: results}, guest_flags + invoice_flags)
    save_report(differences, night)


def main():
    """Show the menu until the user chooses Exit."""
    while True:
        show_start_screen()
        choice = ask_menu_choice()

        if choice == "1":
            run_check()
        elif choice == "2":
            show_help()
        else:
            print("Goodbye")
            return


if __name__ == "__main__":
    try:
        main()
    # Ctrl+C (KeyboardInterrupt) or a closed input (EOFError) end the
    # program with a short message instead of a long error text
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye")
