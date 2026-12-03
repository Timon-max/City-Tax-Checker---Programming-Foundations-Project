# US-5: Count taxable guests
#
# The guests come from validate_guests: arrival and departure are dates
# and stay_amount is a float, so nothing has to be converted here.

from config import CITY_TAX_RATE


def count_nights(arrival, departure):
    """Return the number of nights between arrival and departure (two dates)."""
    return (departure - arrival).days


def count_taxable_persons(guest):
    """Return the persons paying city tax: stay amount / nights / rate."""
    nights = count_nights(guest["arrival"], guest["departure"])

    # validate_guests already leaves out these rows. This check stays so the
    # function never divides by zero, even when it is called on its own:
    # compare_all_rooms catches it and marks the room as "invalid data"
    if nights <= 0:
        raise ValueError("departure must be after arrival")

    persons = guest["stay_amount"] / nights / CITY_TAX_RATE

    # round() because floats are not exact: 29.40 / 4.20 gives 6.999999999999999
    return round(persons)


if __name__ == "__main__":
    from datetime import date

    guest = {"arrival": date(2026, 10, 8), "departure": date(2026, 10, 11), "stay_amount": 25.20}
    print(count_taxable_persons(guest))
