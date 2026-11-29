# US-5: Count taxable guests


from datetime import datetime

from config import CITY_TAX_RATE


def count_nights(arrival, departure):
    """Return the number of nights between arrival and departure."""
    arrival_date = datetime.strptime(arrival, "%d.%m.%Y")

    departure_date = datetime.strptime(departure, "%d.%m.%Y")

    return (departure_date - arrival_date).days


def count_taxable_persons(guest):
    """Return how many persons pay city tax for one Meldeschein.

    Formula: city tax of the whole stay / nights / city tax rate.
    """
    nights = count_nights(guest["arrival"], guest["departure"])

    if nights <= 0:
        raise ValueError("departure must be after arrival")

    persons = float(guest["stay_amount"]) / nights / CITY_TAX_RATE

    return round(persons)


if __name__ == "__main__":
    guest = {"arrival": "08.10.2026", "departure": "11.10.2026", "stay_amount": "25.20"}
    print(count_taxable_persons(guest))