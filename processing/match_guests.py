# US-4: Match guests across both lists


def normalise_surname(surname):
    # Cleans a surname so both lists can be compared: "** Müller" -> "MUELLER"
    replacements = {"Ä": "AE", "Ü": "UE", "Ö": "OE", "É": "E", "È": "E", "À": "A"}
    
    surname = surname.upper()

    for old, new in replacements.items():
        surname = surname.replace(old, new)

    surname = surname.replace("**", "")
    surname = surname.strip()


    return surname



def merge_invoices_per_room(invoices):
    # Adds up all invoices of the same room (guest and company invoice)
    # Takes a list of invoices, returns one entry per room number
    # with surname, persons and city_tax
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
    # Links the guests to the rooms by surname
    # Flags "ambiguous" (same surname in two rooms) and "not matched"
    matches = {}

    for room_number, room in rooms.items():
        matches[room_number] = []          # this room's guest list, still empty

        for guest in guests:
            if normalise_surname(guest["surname"]) == room["surname"]:
                matches[room_number].append(guest)

    return matches


if __name__ == "__main__":
    invoices = [
        {"room": "220", "surname": "** SCHMID", "persons": "1", "city_tax": "4.20"},
        {"room": "220", "surname": "SCHMID", "persons": "1", "city_tax": "4.20"},
        {"room": "101", "surname": "BRUNNER", "persons": "2", "city_tax": "8.40"},
    ]      
    guests = [
        {"surname": "Schmid", "first_name": "Laura"},
        {"surname": "Schmid", "first_name": "Jonas"},
        {"surname": "Brunner", "first_name": "Hans"},
    ]
    rooms = merge_invoices_per_room(invoices)
    print(match_guests(guests, rooms)) 
    
    
    
    print(merge_invoices_per_room(invoices))

