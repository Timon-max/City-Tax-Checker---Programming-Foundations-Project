# US-4: Match guests across both lists

from config import STATUS_AMBIGUOUS


def normalise_surname(surname):
    """Clean a surname so both lists can be compared: "** Müller" -> "MUELLER"."""
    replacements = {"Ä": "AE", "Ü": "UE", "Ö": "OE", "É": "E", "È": "E", "À": "A"}
    
    surname = surname.upper()

    for old, new in replacements.items():
        surname = surname.replace(old, new)

    surname = surname.replace("**", "")
    surname = surname.strip()

    return surname


def merge_invoices_per_room(invoices):
    """Add up all invoices of the same room (guest and company invoice).

    The invoices come from validate_invoices: persons is already an int
    and city_tax a float.
    """
    merged = {}

    for invoice in invoices:
        if invoice["room"] in merged:
            merged[invoice["room"]]["city_tax"] += invoice["city_tax"]
            merged[invoice["room"]]["persons"] += invoice["persons"]
        else:
            merged[invoice["room"]] = {
                "surname": normalise_surname(invoice["surname"]),
                "persons": invoice["persons"],
                "city_tax": invoice["city_tax"],
            }

    return merged


def match_guests(guests, rooms):
    """Link guests to rooms by surname, return (matches, unmatched guests)."""
    matches = {}
    surname_count = {}

    for room in rooms.values():
        if room["surname"] in surname_count:
            surname_count[room["surname"]] += 1
        else:
            surname_count[room["surname"]] = 1

    for room_number, room in rooms.items():
        # Same surname in two rooms: we cannot tell which guest belongs where
        if surname_count[room["surname"]] > 1:
            matches[room_number] = STATUS_AMBIGUOUS
        else:
            matches[room_number] = []
            for guest in guests:
                if normalise_surname(guest["surname"]) == room["surname"]:
                    matches[room_number].append(guest)

    unmatched = []

    for guest in guests:
        if normalise_surname(guest["surname"]) not in surname_count:
            unmatched.append(guest)

    return matches, unmatched


if __name__ == "__main__":
    invoices = [
        {"room": "214", "surname": "MÜLLER", "persons": 1, "city_tax": 4.20},
        {"room": "305", "surname": "MÜLLER", "persons": 1, "city_tax": 4.20},
        {"room": "101", "surname": "BRUNNER", "persons": 1, "city_tax": 4.20},
    ]      
    guests = [
        {"surname": "Müller", "first_name": "Peter"},
        {"surname": "Müller", "first_name": "Eva"},
        {"surname": "Brunner", "first_name": "Hans"},
        {"surname": "Weber", "first_name": "Anna"},
    ]
    rooms = merge_invoices_per_room(invoices)
    
    matches, unmatched = match_guests(guests, rooms)
    print(matches)
    print(unmatched)

