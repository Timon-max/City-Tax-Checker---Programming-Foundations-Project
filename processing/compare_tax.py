# US-6: Compare charged and correct city tax per room

from config import CITY_TAX_RATE
from processing.count_guests import count_taxable_persons
from processing.match_guests import match_guests

def compare_room(room, guests_of_room):
    """Compare the charged city tax of one room with the correct amount."""
    correct_persons = 0

    for guest in guests_of_room:
        correct_persons += count_taxable_persons(guest)

    correct_amount = correct_persons * CITY_TAX_RATE

    difference = round(correct_amount - room["city_tax"], 2)

    if difference == 0:
        status = "ok"
    else:
        status = "difference"


    return {
        "surname": room["surname"],
        "charged_persons": room["persons"],
        "correct_persons": correct_persons,
        "charged_amount": room["city_tax"],
        "correct_amount": round(correct_amount, 2),
        "difference": difference,
        "status": status,
    }


def compare_all_rooms(rooms, guests):
    """Run the comparison for every room and return all results."""
    matches, unmatched = match_guests(guests, rooms)
    results = []

    for room_number, matched in matches.items():
        if matched == "ambiguous":
            results.append({
                "room": room_number,
                "surname": rooms[room_number]["surname"],
                "status": "ambiguous"
            })
        elif matched == []:
            results.append({
                "room": room_number,
                "surname": rooms[room_number]["surname"],
                "status": "not registered"
            })    
        else:
            pass