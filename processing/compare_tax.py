# US-6: Compare charged and correct city tax per room

from config import (CITY_TAX_RATE, STATUS_AMBIGUOUS, STATUS_DIFFERENCE,
                    STATUS_INVALID_DATA, STATUS_NO_CITY_TAX, STATUS_NOT_REGISTERED,
                    STATUS_OK)
from processing.count_guests import count_taxable_persons
from processing.match_guests import match_guests


def compare_room(room, guests_of_room):
    """Compare the charged city tax of one room with the correct amount."""
    correct_persons = 0

    for guest in guests_of_room:
        correct_persons += count_taxable_persons(guest)

    correct_amount = correct_persons * CITY_TAX_RATE

    # round() so that 3 * 4.20 - 12.60 is exactly 0 and not 0.0000000000000018
    difference = round(correct_amount - room["city_tax"], 2)

    if difference == 0:
        status = STATUS_OK
    else:
        status = STATUS_DIFFERENCE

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
        if matched == STATUS_AMBIGUOUS:
            results.append({
                "room": room_number,
                "surname": rooms[room_number]["surname"],
                "status": STATUS_AMBIGUOUS
            })
        elif matched == []:
            results.append({
                "room": room_number,
                "surname": rooms[room_number]["surname"],
                "status": STATUS_NOT_REGISTERED
            })
        else:
            try:
                result = compare_room(rooms[room_number], matched)
                result["room"] = room_number
                results.append(result)
            except ValueError:
                results.append({
                    "room": room_number,
                    "surname": rooms[room_number]["surname"],
                    "status": STATUS_INVALID_DATA
                })

    # Guest on a Meldeschein but in no Morphe room: no city tax was charged
    for guest in unmatched:
        results.append({
            "room": "-",
            "surname": guest["surname"],
            "status": STATUS_NO_CITY_TAX
        })

    return results
