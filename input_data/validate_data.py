# US-2: Validate input data and handle missing guest information
#
# Every row is checked on its own. A bad row gets a flag (file, line,
# surname, reason) and is left out, the other rows are still processed.
from datetime import datetime


def check_guest(guest):
    """Return the reason why a BSCT row is invalid, or None if it is valid.

    Checks in this order: surname, arrival date, departure date,
    departure after arrival, amount. The first problem found is returned.
    """
    if not guest["Name"].strip():
        return "surname missing"

    # The dates in the file are text, so convert them to check them
    try:
        arrival = datetime.strptime(guest["Anreise"], "%d.%m.%Y").date()
    except ValueError:
        return f"arrival {guest["Anreise"]} is not a valid date"

    try:
        departure = datetime.strptime(guest["Abreise"], "%d.%m.%Y").date()
    except ValueError:
        return f"departure {guest["Abreise"]} is not a valid date"

    # A stay needs at least one night
    if departure <= arrival:
        return "departure is not after arrival"

    # float() raises a ValueError if the text is not a number
    try:
        amount = float(guest["Betrag"])
    except ValueError:
        return f"amount {guest["Betrag"]} is not a valid number"

    if amount < 0:
        return f"amount {guest["Betrag"]} is negative"

    return None


def validate_guests(guests):
    """Check every BSCT row.

    Returns the valid guests and a list of flags, one flag
    (file, line, surname, reason) for every row that was left out.
    """
    valid = []
    flags = []

    for index, guest in enumerate(guests):
        # The list starts at 0, the file at line 1 and line 1 is the header
        line = index + 2
        reason = check_guest(guest)
        if reason is None:
            valid.append(guest)
        else:
            flags.append({"file":"BSCT", "line":line, "surname":guest["Name"], "reason": reason})

    return valid, flags


def check_invoice(invoice):
    """Return the reason why a Morphe row is invalid, or None if it is valid.

    Checks in this order: room number, surname, persons, city tax.
    The first problem found is returned.
    """
    if not invoice["Room:"].strip():
        return "room number is missing"

    if not invoice["Name"].strip():
        return "surname missing"

    # isdigit() is only True for whole numbers like 0, 1, 2
    if not invoice["Nbp"].strip().isdigit():
        return f"persons {invoice["Nbp"]} is not a whole number"

    # An empty city tax is valid: nothing was charged on this invoice
    # (the company invoice of the room carries the city tax)
    if not invoice["CITY TAX"].strip():
        return None

    try:
        amount = float(invoice["CITY TAX"])
    except ValueError:
        return f"amount {invoice["CITY TAX"]} is not a valid number"

    if amount < 0:
        return f"amount {invoice["CITY TAX"]} is negative"

    return None


def validate_invoices(invoices):
    """Check every Morphe row.

    Returns the valid invoices and a list of flags, one flag
    (file, line, surname, reason) for every row that was left out.
    """
    valid = []
    flags = []

    for index, invoice in enumerate(invoices):
        # The list starts at 0, the file at line 1 and line 1 is the header
        line = index + 2
        reason = check_invoice(invoice)
        if reason is None:
            # Copy, so the rows that were loaded are not changed
            invoice = dict(invoice)
            # The comparison needs a number, so an empty city tax becomes 0
            if not invoice["CITY TAX"].strip():
                invoice["CITY TAX"] = "0"
            valid.append(invoice)
        else:
            flags.append({"file": "Morphe", "line":line, "surname": invoice["Name"], "reason": reason})

    return valid, flags


# Quick manual test: python -m input_data.validate_data
if __name__ == "__main__":
    invoices = [
        {"Room:": "101", "Nbp": "2", "Name": "BRUNNER", "CITY TAX": ""},
        {"Room:": "101", "Nbp": "0", "Name": "** BRUNNER", "CITY TAX": "8.4"},
        {"Room:": "", "Nbp": "1", "Name": "WEBER", "CITY TAX": "4.2"},
        {"Room:": "102", "Nbp": "x", "Name": "ROSSI", "CITY TAX": "4.2"},
    ]
    valid, flags = validate_invoices(invoices)
    print(len(valid), "valid")
    for flag in flags:
        print(flag)
    guests = [
        {"Name": "BRUNNER", "Anreise": "26.09.2026", "Abreise": "28.09.2026", "Betrag": "25.2"},
        {"Name": "ZANETTI", "Anreise": "26.09.2026", "Abreise": "26.09.2026", "Betrag": "8.4"},
        {"Name": "", "Anreise": "26.09.2026", "Abreise": "27.09.2026", "Betrag": "4.2"},
        {"Name": "WEBER", "Anreise": "31.09.2026", "Abreise": "27.09.2026", "Betrag": "4.2"},
    ]
    validate_guests, guest_flags = validate_guests(guests)
    print (len(validate_guests), "valid guests")
    for flag in guest_flags:
        print(flag)
