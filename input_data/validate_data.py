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
        return f"persons{invoice["Nbp"]} is not a whole number"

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
            valid.append(invoice)
        else:
            flags.append({"file": "Morphe", "line":line, "surname": invoice["Name"], "reason": reason})

    return valid, flags
