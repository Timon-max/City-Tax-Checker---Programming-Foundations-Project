# US-2: Validate input data and handle missing guest information
#
# Every row is checked on its own. A bad row gets a flag (file, line,
# surname, kind, reason) and is left out, the other rows are still processed.
# kind is one of the FLAG_... names of config.py, reason is the text for the user.
#
# The files only contain text. The validation is the only place where the
# text is turned into real values (dates, numbers), so the rest of the
# program can compare and calculate without converting again.
from datetime import datetime

from config import (DATE_FORMAT, FLAG_INVALID_DATE, FLAG_INVALID_NUMBER,
                    FLAG_MISSING_VALUE, FLAG_NO_NIGHT)


def parse_date(text):
    """Turn "26.09.2026" into a date. Raises a ValueError if it is not a real date."""
    return datetime.strptime(text.strip(), DATE_FORMAT).date()


def check_guest(guest):
    """Check one BSCT row.

    Returns (clean guest, None) if the row is valid, or (None, (kind, reason)).
    The clean guest has real values: arrival and departure are dates,
    stay_amount is a float. Checks in this order: surname, arrival date,
    departure date, departure after arrival, amount. The first problem
    found is returned.
    """
    surname = guest["surname"].strip()
    if not surname:
        return None, (FLAG_MISSING_VALUE, "surname missing")

    if not guest["arrival"].strip():
        return None, (FLAG_MISSING_VALUE, "arrival missing")
    try:
        arrival = parse_date(guest["arrival"])
    except ValueError:
        return None, (FLAG_INVALID_DATE, f"arrival {guest['arrival']} is not a valid date")

    if not guest["departure"].strip():
        return None, (FLAG_MISSING_VALUE, "departure missing")
    try:
        departure = parse_date(guest["departure"])
    except ValueError:
        return None, (FLAG_INVALID_DATE, f"departure {guest['departure']} is not a valid date")

    # A stay needs at least one night
    if departure <= arrival:
        return None, (FLAG_NO_NIGHT, "departure is not after arrival")

    if not guest["stay_amount"].strip():
        return None, (FLAG_MISSING_VALUE, "amount missing")
    # float() raises a ValueError if the text is not a number
    try:
        amount = float(guest["stay_amount"])
    except ValueError:
        return None, (FLAG_INVALID_NUMBER, f"amount {guest['stay_amount']} is not a valid number")

    if amount < 0:
        return None, (FLAG_INVALID_NUMBER, f"amount {guest['stay_amount']} is negative")

    clean_guest = {
        "surname": surname,
        "arrival": arrival,
        "departure": departure,
        "stay_amount": amount,
    }
    return clean_guest, None


def validate_guests(guests):
    """Check every BSCT row.

    Returns the valid guests (with real values, see check_guest) and a list
    of flags, one flag (file, line, surname, kind, reason) for every row that was
    left out.
    """
    valid = []
    flags = []

    for index, guest in enumerate(guests):
        # The list starts at 0, the file at line 1 and line 1 is the header
        line = index + 2
        clean_guest, problem = check_guest(guest)
        if problem is None:
            valid.append(clean_guest)
        else:
            kind, reason = problem
            flags.append({"file": "BSCT", "line": line, "surname": guest["surname"],
                          "kind": kind, "reason": reason})

    return valid, flags


def check_invoice(invoice):
    """Check one Morphe row.

    Returns (clean invoice, None) if the row is valid, or (None, (kind, reason)).
    The clean invoice has real values: persons is an int, city_tax a float.
    Checks in this order: room number, surname, persons, city tax.
    The first problem found is returned.
    """
    room = invoice["room"].strip()
    if not room:
        return None, (FLAG_MISSING_VALUE, "room number is missing")

    # Not stripped further: "** SCHMID" is cleaned later by normalise_surname
    surname = invoice["surname"].strip()
    if not surname:
        return None, (FLAG_MISSING_VALUE, "surname missing")

    # isdigit() is only True for whole numbers like 0, 1, 2
    persons = invoice["persons"].strip()
    if not persons.isdigit():
        return None, (FLAG_INVALID_NUMBER, f"persons {invoice['persons']} is not a whole number")

    # An empty city tax is valid: nothing was charged on this invoice
    # (the company invoice of the room carries the city tax), so it counts as 0
    city_tax = invoice["city_tax"].strip()
    if not city_tax:
        amount = 0.0
    else:
        try:
            amount = float(city_tax)
        except ValueError:
            return None, (FLAG_INVALID_NUMBER, f"amount {invoice['city_tax']} is not a valid number")

        if amount < 0:
            return None, (FLAG_INVALID_NUMBER, f"amount {invoice['city_tax']} is negative")

    clean_invoice = {
        "room": room,
        "surname": surname,
        "persons": int(persons),
        "city_tax": amount,
    }
    return clean_invoice, None


def validate_invoices(invoices):
    """Check every Morphe row.

    Returns the valid invoices (with real values, see check_invoice) and a
    list of flags, one flag (file, line, surname, kind, reason) for every row that
    was left out.
    """
    valid = []
    flags = []

    for index, invoice in enumerate(invoices):
        # The list starts at 0, the file at line 1 and line 1 is the header
        line = index + 2
        clean_invoice, problem = check_invoice(invoice)
        if problem is None:
            valid.append(clean_invoice)
        else:
            kind, reason = problem
            flags.append({"file": "Morphe", "line": line, "surname": invoice["surname"],
                          "kind": kind, "reason": reason})

    return valid, flags


# Quick manual test: python -m input_data.validate_data
if __name__ == "__main__":
    invoices = [
        {"room": "101", "persons": "2", "surname": "BRUNNER", "city_tax": ""},
        {"room": "101", "persons": "0", "surname": "** BRUNNER", "city_tax": "8.4"},
        {"room": "", "persons": "1", "surname": "WEBER", "city_tax": "4.2"},
        {"room": "102", "persons": "x", "surname": "ROSSI", "city_tax": "4.2"},
    ]
    valid_invoices, invoice_flags = validate_invoices(invoices)
    print(len(valid_invoices), "valid invoices")
    for invoice in valid_invoices:
        print(invoice)
    for flag in invoice_flags:
        print(flag)

    guests = [
        {"surname": "BRUNNER", "arrival": "26.09.2026", "departure": "28.09.2026", "stay_amount": "25.2"},
        {"surname": "ZANETTI", "arrival": "26.09.2026", "departure": "26.09.2026", "stay_amount": "8.4"},
        {"surname": "", "arrival": "26.09.2026", "departure": "27.09.2026", "stay_amount": "4.2"},
        {"surname": "WEBER", "arrival": "31.09.2026", "departure": "27.09.2026", "stay_amount": "4.2"},
        {"surname": "ROSSI", "arrival": "26.09.2026", "departure": "", "stay_amount": "4.2"},
    ]
    valid_guests, guest_flags = validate_guests(guests)
    print(len(valid_guests), "valid guests")
    for guest in valid_guests:
        print(guest)
    for flag in guest_flags:
        print(flag)
