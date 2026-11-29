# US-4: Match guests across both lists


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

    Takes a list of invoices and returns a dictionary with one entry
    per room number, holding surname, persons and city_tax.
    """
    merged = {}

    for invoice in invoices:
        if invoice["room"] in merged:
            merged[invoice["room"]]["city_tax"] += float(invoice["city_tax"])
            merged[invoice["room"]]["persons"] += int(invoice["persons"])
        else:
            merged[invoice["room"]] = {
                "surname": normalise_surname(invoice["surname"]),
                "persons": int(invoice["persons"]),
                "city_tax": float(invoice["city_tax"]),
            }

    return merged    



def match_guests(guests, rooms):
    """Link the guests to the rooms by surname.

    Returns two things: a dictionary with one entry per room number (the
    list of its guests, or "ambiguous" if the same surname is in more than
    one room), and a list of guests whose surname is in no room.
    """
    
    matches = {}

    surname_count = {}

    for room in rooms.values():
        if room["surname"] in surname_count:
            surname_count[room["surname"]] += 1
        else:
            surname_count[room["surname"]] = 1  

            

    for room_number, room in rooms.items():
        if surname_count[room["surname"]] > 1:
            matches[room_number] = "ambiguous"
        else:
            matches[room_number] = []       # this room's guest list, still empty 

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
        {"room": "214", "surname": "MÜLLER", "persons": "1", "city_tax": "4.20"},
        {"room": "305", "surname": "MÜLLER", "persons": "1", "city_tax": "4.20"},
        {"room": "101", "surname": "BRUNNER", "persons": "1", "city_tax": "4.20"},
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

