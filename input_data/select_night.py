# US-3: Select the night to check

from datetime import datetime, timedelta

# Above this number of nights the list is too long, only the range is shown
MAX_NIGHTS_LISTED = 31



def count_guests_per_night(guests):
    """Return {night: number of guests staying}, sorted by night."""
    counts = {}

    for guest in guests:
        night = datetime.strptime(guest["Anreise"], "%d.%m.%Y").date()
        departure = datetime.strptime(guest["Abreise"], "%d.%m.%Y").date()
        # Every night from arrival to the night before departure
        while night < departure:
            if night in counts:
                counts[night] += 1
            else:
                counts[night] = 1
            night += timedelta(days=1)

    return dict(sorted(counts.items()))


def show_nights(counts):
    """Print the nights of the BSCT file and return the suggested night.

    The suggestion is the night with the most guests: the BSCT export is
    made around the day of the Morphe report, so this is usually that night.
    """
    nights = list(counts)
    suggested = max(counts, key=counts.get)

    print(f"\nNights in the BSCT file: {nights[0]:%d.%m.%Y} - {nights[-1]:%d.%m.%Y}")
    if len(nights) <= MAX_NIGHTS_LISTED:
        for number, night in enumerate(nights, start=1):
            word = "guest" if counts[night] == 1 else "guests"
            marker = "  <- suggested" if night == suggested else ""
            print(f"  {number:>2}) {night:%d.%m.%Y}  {counts[night]:>3} {word}{marker}")

    return suggested


def ask_check_night(guests=()):
    """Ask for the night to check until a valid date is entered.

    With guests, their nights are listed with a number, and pressing
    Enter picks the suggested night (the one with the most guests).
    """
    counts = count_guests_per_night(guests)
    nights = list(counts)

    if counts:
        suggested = show_nights(counts)
        question = f"Night to check (number, DD.MM.YYYY or Enter for {suggested:%d.%m.%Y}): "
    else:
        suggested = None
        question = "Night to check (DD.MM.YYYY): "

    while True:
        text = input(question).strip()

        if text == "" and suggested is not None:
            return suggested

        # A number picks a night from the list (only when the list is shown)
        if text.isdigit() and counts and len(nights) <= MAX_NIGHTS_LISTED:
            number = int(text)
            if 1 <= number <= len(nights):
                return nights[number - 1]
            print(f"{text}: please enter a number from 1 to {len(nights)} or a date")
            continue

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
    night = ask_check_night(guests)
    staying = keep_guests_staying(guests, night)
    for guest in staying:
        print(guest["Name"])
