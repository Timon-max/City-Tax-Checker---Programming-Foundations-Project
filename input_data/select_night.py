# US-3: Select the night to check

from datetime import datetime


def ask_check_night():
    """Ask for the night to check until the date is valid.

    The receptionist types DD.MM.YYYY. Returns it as a date object.
    """
    while True:
        text = input("Night to check (DD.MM.YYYY): ").strip()
        try:
            # strptime turns the text into a date and raises a ValueError
            # if it is not a real date (for example 31.09.2026)
            return datetime.strptime(text, "%d.%m.%Y").date()
        except ValueError:
            print(f"{text} is not a valid date")


def keep_guests_staying(guests, night):
    """Keep only the guests who sleep in the hotel on the given night.

    A guest stays on night D if arrival <= D < departure, so a guest who
    leaves on D is not counted. Returns a list with the matching rows.
    """
    staying = []
    for guest in guests:
        # The dates in the file are text, so convert them to compare them
        arrival = datetime.strptime(guest["Anreise"], "%d.%m.%Y").date()
        departure = datetime.strptime(guest["Abreise"], "%d.%m.%Y").date()
        if arrival <= night < departure:
            staying.append(guest)
    return staying


# Quick manual test: python input_data/select_night.py
if __name__ == "__main__":
    guests = [
        {"Name": "BRUNNER", "Anreise": "26.09.2026", "Abreise": "28.09.2026"},
        {"Name": "ZANETTI", "Anreise": "24.09.2026", "Abreise": "26.09.2026"},
    ]
    night = ask_check_night()
    staying = keep_guests_staying(guests, night)
    for guest in staying:
        print(guest["Name"])
