# US-5: Count taxable guests


from datetime import datetime

from config import CITY_TAX_RATE


def count_nights(arrival, departure):
    """Return the number of nights between arrival and departure."""
    arrival_date = datetime.strptime(arrival, "%d.%m.%Y")

    departure_date = datetime.strptime(departure, "%d.%m.%Y")

    return (departure_date - arrival_date).days


def count_taxable_persons(guest):
    """Return the persons paying city tax: stay amount / nights / rate."""
    nights = count_nights(guest["arrival"], guest["departure"])

    # compare_all_rooms catches this and marks the room as "invalid data"
    if nights <= 0:
        raise ValueError("departure must be after arrival")

    persons = float(guest["stay_amount"]) / nights / CITY_TAX_RATE

    # round() because floats are not exact: 29.40 / 4.20 gives 6.999999999999999
    return round(persons)


if __name__ == "__main__":
    guest = {"arrival": "08.10.2026", "departure": "11.10.2026", "stay_amount": "25.20"}
    print(count_taxable_persons(guest))