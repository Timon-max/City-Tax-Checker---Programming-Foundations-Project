# US-2: Validate input data and handle missing guest information
from datetime import datetime


def check_guest(guest):
    """Return the reason why a BSCT row is invalid, or None if it is valid."""
    if not guest["Name"].strip():
        return "surname missing"

    try:
        arrival = datetime.strptime(guest["Anreise"], "%d.%m.%Y").date()
    except ValueError:
        return f"arrival {guest["Anreise"]} is not a valid date"

    try:
        departure = datetime.strptime(guest["Abreise"], "%d.%m.%Y").date()
    except ValueError:
        return f"departure {guest["Abreise"]} is not a valid date"

    if departure <= arrival:
        return "departure is not after arrival"

    try:
        amount = float(guest["Betrag"])
    except ValueError:
        return f"amount {guest["Betrag"]} is not a valid number"

    if amount < 0:
        return f"amount {guest["Betrag"]} is negative"
    
    return None

    
def validate_guests(guests):
    """Check every BSCT row. Return the valid guests and a list of flags."""
    valid = []
    flags = []

    for index, guest in enumerate(guests):
        line = index + 2
        reason = check_guest(guest)
        if reason is None:
            valid.append(guest)
        else:
            flags.append({"file":"BSCT", "line":line, "surname":guest["Name"], "reason": reason})
    return valid, flags


def check_invoice(invoice):
    """Return the reason why a Morphe row is invalid, or None if it is valid."""
    if not invoice["Room:"].strip():
        return "room number is missing"

    if not invoice["Name"].strip():
        return "surname missing"
    if not invoice["Nbp"].strip().isdigit():
        return f"persons {invoice["Nbp"]} is not a whole number"
    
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
    """Check every Morphe row. Return the valid invoices and a list of flags."""
    valid = []
    flags = []

    for index, invoice in enumerate(invoices):
        line = index + 2
        reason = check_invoice(invoice)
        if reason is None:
            if not invoice["CITY TAX"].strip():
                invoice["CITY TAX"] = "0"
            valid.append(invoice)
        else:
            flags.append({"file": "Morphe", "line":line, "surname": invoice["Name"], "reason": reason})

    return valid, flags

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
