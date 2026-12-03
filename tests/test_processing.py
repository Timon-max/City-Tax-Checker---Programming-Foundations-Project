# Tests for US-4 to US-6: match guests, count taxable persons, compare per room
# The test cases 1 to 7 are the ones of the README (Test cases processing).

from datetime import date

import pytest

from config import (STATUS_AMBIGUOUS, STATUS_DIFFERENCE, STATUS_INVALID_DATA,
                    STATUS_NO_CITY_TAX, STATUS_NOT_REGISTERED, STATUS_OK)
from processing.compare_tax import compare_all_rooms
from processing.count_guests import count_nights, count_taxable_persons
from processing.match_guests import match_guests, merge_invoices_per_room, normalise_surname

OCT8 = date(2026, 10, 8)
OCT9 = date(2026, 10, 9)


def invoice(room, surname, persons=1, city_tax=4.20):
    """One Morphe invoice as it comes from validate_invoices."""
    return {"room": room, "surname": surname, "persons": persons, "city_tax": city_tax}


def guest(surname, stay_amount, arrival=OCT8, departure=OCT9):
    """One Meldeschein as it comes from validate_guests."""
    return {"surname": surname, "arrival": arrival, "departure": departure, "stay_amount": stay_amount}


def status_per_room(results):
    """{room: status}, or {surname: status} for the guests without a room."""
    statuses = {}
    for result in results:
        if result["room"] == "-":
            statuses[result["surname"]] = result["status"]
        else:
            statuses[result["room"]] = result["status"]
    return statuses


# --- US-4: match guests ---

@pytest.mark.parametrize("surname, expected", [
    ("Müller", "MUELLER"),
    ("** SCHMID", "SCHMID"),
    ("  brunner ", "BRUNNER"),
    ("Hönegger", "HOENEGGER"),
])
def test_normalise_surname(surname, expected):
    assert normalise_surname(surname) == expected


def test_guest_and_company_invoice_are_added_up():
    rooms = merge_invoices_per_room([invoice("220", "** SCHMID"), invoice("220", "SCHMID")])

    assert rooms == {"220": {"surname": "SCHMID", "persons": 2, "city_tax": 8.40}}


def test_same_surname_in_two_rooms_is_ambiguous():
    rooms = merge_invoices_per_room([invoice("214", "MÜLLER"), invoice("305", "MÜLLER"),
                                     invoice("101", "BRUNNER")])
    guests = [guest("Müller", 4.20), guest("Brunner", 4.20), guest("Weber", 4.20)]

    matches, unmatched = match_guests(guests, rooms)

    assert matches["214"] == STATUS_AMBIGUOUS
    assert matches["305"] == STATUS_AMBIGUOUS
    assert matches["101"] == [guests[1]]
    assert unmatched == [guests[2]]


# --- US-5: count taxable persons ---

def test_count_nights():
    assert count_nights(date(2026, 10, 8), date(2026, 10, 11)) == 3


def test_taxable_persons_from_the_stay_amount():
    """Example US-5: 3 nights and 25.20 CHF -> 2 persons."""
    assert count_taxable_persons(guest("X", 25.20, OCT8, date(2026, 10, 11))) == 2


def test_rounding_gives_whole_persons():
    """29.40 / 4.20 is 6.999999999999999 for the computer, it must give 7."""
    assert count_taxable_persons(guest("X", 29.40)) == 7


def test_stay_without_night_raises():
    with pytest.raises(ValueError):
        count_taxable_persons(guest("X", 4.20, OCT8, OCT8))


# --- US-6: compare per room (README test cases 1 to 7) ---

@pytest.fixture
def results():
    invoices = [
        invoice("101", "BRUNNER"),
        invoice("410", "HUBER"),
        invoice("220", "** SCHMID"),
        invoice("220", "SCHMID"),
        invoice("214", "MÜLLER"),
        invoice("305", "MÜLLER"),
        invoice("603", "FREI"),
        invoice("502", "KELLER"),
    ]
    guests = [
        guest("Brunner", 8.40),
        guest("Huber", 4.20),
        guest("Schmid", 8.40),
        guest("Müller", 4.20),
        guest("Weber", 4.20),
        # Not possible after validate_guests, compare_all_rooms must still go on
        guest("Keller", 4.20, OCT8, OCT8),
    ]
    return compare_all_rooms(merge_invoices_per_room(invoices), guests)


def test_case_1_difference(results):
    brunner = [result for result in results if result["room"] == "101"][0]

    assert brunner == {"room": "101", "surname": "BRUNNER", "charged_persons": 1,
                       "correct_persons": 2, "charged_amount": 4.20, "correct_amount": 8.40,
                       "difference": 4.20, "status": STATUS_DIFFERENCE}


def test_case_2_correct_room_is_ok(results):
    assert status_per_room(results)["410"] == STATUS_OK


def test_case_3_split_invoices_are_ok(results):
    assert status_per_room(results)["220"] == STATUS_OK


def test_case_4_same_surname_is_ambiguous(results):
    statuses = status_per_room(results)
    assert statuses["214"] == STATUS_AMBIGUOUS
    assert statuses["305"] == STATUS_AMBIGUOUS


def test_case_5_invoice_without_meldeschein(results):
    assert status_per_room(results)["603"] == STATUS_NOT_REGISTERED


def test_case_6_meldeschein_without_invoice(results):
    assert status_per_room(results)["Weber"] == STATUS_NO_CITY_TAX


def test_case_7_invalid_data_does_not_stop_the_check(results):
    statuses = status_per_room(results)
    assert statuses["502"] == STATUS_INVALID_DATA
    # All the other rooms are still listed
    assert len(statuses) == 8
