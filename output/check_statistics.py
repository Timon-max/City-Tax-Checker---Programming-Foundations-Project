# US-7: Show statistics about the check

import calendar
from datetime import date, timedelta

from config import (ALL_STATUSES, COMPARED_STATUSES, FLAG_MISSING_VALUE,
                    STATUS_AMBIGUOUS, STATUS_DIFFERENCE, STATUS_INVALID_DATA,
                    STATUS_NO_CITY_TAX, STATUS_NOT_REGISTERED, STATUS_OK)

MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]


def format_chf(amount):
    """Amount in CHF with exactly 2 decimals: 4.2 -> "4.20"."""
    return f"{amount:.2f}"


def format_difference(amount):
    """Difference with a sign: 4.2 -> "+4.20", -4.2 -> "-4.20", 0 -> "0.00"."""
    # Also catches -0.0, which a subtraction can give
    if round(amount, 2) == 0:
        return "0.00"
    return f"{amount:+.2f}"


def count_statuses(results):
    """Count how many rooms have each status (ok, difference, ambiguous, ...)."""
    counts = {}
    for status in ALL_STATUSES:
        counts[status] = 0

    for result in results:
        counts[result["status"]] += 1

    return counts


def add_up_amounts(results):
    """Add up charged, correct and difference of the compared rooms only."""
    charged = 0
    correct = 0
    difference = 0

    for result in results:
        # Ambiguous and not matched rooms have no amounts: manual check first
        if result["status"] in COMPARED_STATUSES:
            charged += result["charged_amount"]
            correct += result["correct_amount"]
            # Sum of the listed differences, so the total always matches the table
            difference += result["difference"]

    # round() because 4.20 + 8.40 gives 12.600000000000001
    return {
        "charged": round(charged, 2),
        "correct": round(correct, 2),
        "difference": round(difference, 2),
    }


def group_flags(flags):
    """Count the unclear records per kind, for example {"missing value": 2}.

    The kind is set by the data validation (FLAG_... names in config.py),
    so the statistics never have to read the text of the reason.
    """
    groups = {}

    for flag in flags:
        group = flag["kind"]
        if group in groups:
            groups[group] += 1
        else:
            groups[group] = 1

    return groups


def calculate_statistics(results, flags):
    """Return the numbers of the check as a dictionary."""
    counts = count_statuses(results)

    # Only rooms with status ok or difference could really be compared
    checked = counts[STATUS_OK] + counts[STATUS_DIFFERENCE]

    # No room compared: 0 % instead of a division by zero
    if checked > 0:
        share = counts[STATUS_DIFFERENCE] / checked * 100
    else:
        share = 0

    statistics = {
        "checked": checked,
        "ok": counts[STATUS_OK],
        "with_difference": counts[STATUS_DIFFERENCE],
        "ambiguous": counts[STATUS_AMBIGUOUS],
        "not_matched": counts[STATUS_NOT_REGISTERED] + counts[STATUS_NO_CITY_TAX],
        "invalid_data": counts[STATUS_INVALID_DATA],
        "unclear": len(flags),
        "unclear_groups": group_flags(flags),
        "difference_share": round(share, 1),
    }
    statistics.update(add_up_amounts(results))

    return statistics


def totals_per_day(results_per_night):
    """Return (date, totals) for every night of the period, sorted by date."""
    days = []

    for night in sorted(results_per_night):
        days.append((night, add_up_amounts(results_per_night[night])))

    return days


def add_totals(total, totals):
    """Add the amounts of totals to total (both are dictionaries)."""
    for key in ("charged", "correct", "difference"):
        total[key] = round(total[key] + totals[key], 2)


def totals_per_week(results_per_night):
    """Return (label, totals) for every week (Monday to Sunday) of the period."""
    nights = sorted(results_per_night)
    weeks = {}

    for night, totals in totals_per_day(results_per_night):
        # weekday() is 0 on Monday, so this goes back to the Monday of the week
        monday = night - timedelta(days=night.weekday())
        if monday not in weeks:
            weeks[monday] = {"charged": 0, "correct": 0, "difference": 0}
        add_totals(weeks[monday], totals)

    lines = []
    for monday, totals in weeks.items():
        sunday = monday + timedelta(days=6)
        label = f"{monday:%d.%m.%Y} - {sunday:%d.%m.%Y}"
        # A week that starts before or ends after the period is not complete
        if monday < nights[0] or sunday > nights[-1]:
            label += " (partial)"
        lines.append((label, totals))

    return lines


def totals_per_month(results_per_night):
    """Return (label, totals) for every calendar month of the period."""
    nights = sorted(results_per_night)
    months = {}

    for night, totals in totals_per_day(results_per_night):
        month = (night.year, night.month)
        if month not in months:
            months[month] = {"charged": 0, "correct": 0, "difference": 0}
        add_totals(months[month], totals)

    lines = []
    for (year, month), totals in months.items():
        label = f"{MONTH_NAMES[month - 1]} {year}"
        # monthrange() returns (first weekday, number of days in the month)
        days_in_month = calendar.monthrange(year, month)[1]
        first_day = date(year, month, 1)
        last_day = date(year, month, days_in_month)
        if first_day < nights[0] or last_day > nights[-1]:
            label += " (partial)"
        lines.append((label, totals))

    return lines


def print_totals_table(title, lines):
    """Print one table of totals (per day, per week or per month)."""
    print(f"\n{title}")
    print(f"{'':<34}{'Charged':>10}{'Correct':>10}{'Difference':>12}")
    for label, totals in lines:
        print(f"{label:<34}{format_chf(totals['charged']):>10}"
              f"{format_chf(totals['correct']):>10}"
              f"{format_difference(totals['difference']):>12}")


def print_statistics(results_per_night, flags):
    """Print the statistics section of the report (US-7)."""
    all_results = []
    for results in results_per_night.values():
        all_results += results

    statistics = calculate_statistics(all_results, flags)

    print("\nSTATISTICS")
    print(f"Rooms checked: {statistics['checked']}, "
          f"correct: {statistics['ok']}, "
          f"with difference: {statistics['with_difference']}, "
          f"ambiguous: {statistics['ambiguous']}, "
          f"guests not matched: {statistics['not_matched']}")

    if statistics["invalid_data"] > 0:
        print(f"Rooms with invalid data: {statistics['invalid_data']}")

    # "Unclear data: 1 (missing date of birth: 1)"
    groups = []
    for reason, count in statistics["unclear_groups"].items():
        groups.append(f"{reason}: {count}")
    if groups:
        print(f"Unclear data: {statistics['unclear']} ({', '.join(groups)})")
    else:
        print("Unclear data: 0")

    print(f"Charged: {format_chf(statistics['charged'])}, "
          f"Correct: {format_chf(statistics['correct'])}, "
          f"Difference: {format_difference(statistics['difference'])}")
    print(f"Rooms with a difference: {statistics['difference_share']:.1f} %")

    print_totals_table("Per day", [
        (f"{night:%d.%m.%Y}", totals) for night, totals in totals_per_day(results_per_night)
    ])

    # Weeks and months only make sense for a period of more than one day
    if len(results_per_night) > 1:
        print_totals_table("Per week", totals_per_week(results_per_night))
        print_totals_table("Per month", totals_per_month(results_per_night))


if __name__ == "__main__":
    results = [
        {"room": "101", "surname": "BRUNNER", "charged_persons": 2, "correct_persons": 3,
         "charged_amount": 8.40, "correct_amount": 12.60, "difference": 4.20, "status": STATUS_DIFFERENCE},
        {"room": "220", "surname": "SCHMID", "charged_persons": 2, "correct_persons": 2,
         "charged_amount": 8.40, "correct_amount": 8.40, "difference": 0.0, "status": STATUS_OK},
        {"room": "118", "surname": "ROSSI", "charged_persons": 1, "correct_persons": 1,
         "charged_amount": 4.20, "correct_amount": 4.20, "difference": 0.0, "status": STATUS_OK},
        {"room": "214", "surname": "MUELLER", "status": STATUS_AMBIGUOUS},
        {"room": "305", "surname": "MUELLER", "status": STATUS_AMBIGUOUS},
        {"room": "-", "surname": "Weber", "status": STATUS_NO_CITY_TAX},
    ]
    flags = [
        {"file": "BSCT", "line": 11, "surname": "Rossi", "kind": FLAG_MISSING_VALUE,
         "reason": "departure missing"},
    ]

    # Example US-7: check of the night 08.10.2026
    print_statistics({date(2026, 10, 8): results}, flags)

    # Edge case US-7: period 28.09.2026 to 04.10.2026, one full week, two partial months
    results_per_night = {}
    for day in range(7):
        results_per_night[date(2026, 9, 28) + timedelta(days=day)] = results
    print_statistics(results_per_night, [])
