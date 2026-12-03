# Tests for US-2: Validate input data

from datetime import date

import pytest

from config import FLAG_INVALID_DATE, FLAG_INVALID_NUMBER, FLAG_MISSING_VALUE, FLAG_NO_NIGHT
from input_data.validate_data import validate_guests, validate_invoices


def guest(surname="BRUNNER", arrival="26.09.2026", departure="28.09.2026", stay_amount="25.2"):
    """One BSCT row as it comes from load_both_lists (only texts)."""
    return {"surname": surname, "arrival": arrival, "departure": departure, "stay_amount": stay_amount}


def invoice(room="001", persons="2", surname="BRUNNER", city_tax="8.4"):
    """One Morphe row as it comes from load_both_lists (only texts)."""
    return {"room": room, "persons": persons, "surname": surname, "city_tax": city_tax}


def test_valid_guest_gets_real_values():
    valid, flags = validate_guests([guest()])

    assert flags == []
    assert valid == [{"surname": "BRUNNER", "arrival": date(2026, 9, 26),
                      "departure": date(2026, 9, 28), "stay_amount": 25.2}]


@pytest.mark.parametrize("row, kind, reason", [
    (guest(surname=" "), FLAG_MISSING_VALUE, "surname missing"),
    (guest(arrival=""), FLAG_MISSING_VALUE, "arrival missing"),
    (guest(arrival="31.09.2026"), FLAG_INVALID_DATE, "arrival 31.09.2026 is not a valid date"),
    (guest(departure=""), FLAG_MISSING_VALUE, "departure missing"),
    (guest(departure="abc"), FLAG_INVALID_DATE, "departure abc is not a valid date"),
    (guest(departure="26.09.2026"), FLAG_NO_NIGHT, "departure is not after arrival"),
    (guest(stay_amount=""), FLAG_MISSING_VALUE, "amount missing"),
    (guest(stay_amount="x"), FLAG_INVALID_NUMBER, "amount x is not a valid number"),
    (guest(stay_amount="-4.2"), FLAG_INVALID_NUMBER, "amount -4.2 is negative"),
])
def test_invalid_guest_is_flagged(row, kind, reason):
    valid, flags = validate_guests([row])

    assert valid == []
    assert flags[0]["kind"] == kind
    assert flags[0]["reason"] == reason


def test_flag_names_file_line_and_surname():
    """The list starts at 0 and line 1 of the file is the header, so row 2 is line 3."""
    _, flags = validate_guests([guest(), guest(surname="WEBER", arrival="31.09.2026")])

    assert flags == [{"file": "BSCT", "line": 3, "surname": "WEBER", "kind": FLAG_INVALID_DATE,
                      "reason": "arrival 31.09.2026 is not a valid date"}]


def test_invalid_rows_do_not_stop_the_check():
    valid, flags = validate_guests([guest(surname=""), guest(), guest(departure="")])

    assert len(valid) == 1
    assert len(flags) == 2


def test_valid_invoice_gets_real_values():
    valid, flags = validate_invoices([invoice()])

    assert flags == []
    assert valid == [{"room": "001", "surname": "BRUNNER", "persons": 2, "city_tax": 8.4}]


def test_empty_city_tax_counts_as_zero_and_rows_are_not_changed():
    rows = [invoice(city_tax="")]

    valid, _ = validate_invoices(rows)

    assert valid[0]["city_tax"] == 0.0
    # The loaded row stays as it was
    assert rows[0]["city_tax"] == ""


@pytest.mark.parametrize("row, kind, reason", [
    (invoice(room=""), FLAG_MISSING_VALUE, "room number is missing"),
    (invoice(surname=""), FLAG_MISSING_VALUE, "surname missing"),
    (invoice(persons="x"), FLAG_INVALID_NUMBER, "persons x is not a whole number"),
    (invoice(persons="1.5"), FLAG_INVALID_NUMBER, "persons 1.5 is not a whole number"),
    (invoice(city_tax="abc"), FLAG_INVALID_NUMBER, "amount abc is not a valid number"),
    (invoice(city_tax="-1"), FLAG_INVALID_NUMBER, "amount -1 is negative"),
])
def test_invalid_invoice_is_flagged(row, kind, reason):
    valid, flags = validate_invoices([row])

    assert valid == []
    assert flags[0]["file"] == "Morphe"
    assert flags[0]["kind"] == kind
    assert flags[0]["reason"] == reason
