# US-8: Display the report of differences

from config import (FLAG_MISSING_VALUE, STATUS_AMBIGUOUS, STATUS_DIFFERENCE,
                    STATUS_INVALID_DATA, STATUS_NO_CITY_TAX, STATUS_NOT_REGISTERED,
                    STATUS_OK)
from output.check_statistics import format_chf, format_difference, print_statistics

DIFFERENCE_COLUMNS = ["Date", "Room", "Surname", "Persons Charged", "Correct Persons",
                      "Amount Charged", "Correct Amount", "Difference"]
MANUAL_CHECK_COLUMNS = ["Date", "Room", "Surname", "Reason"]

# Reason shown in "Needs manual check" for the statuses that cannot be compared
# (ambiguous gets its own reason with the room numbers, see ambiguous_reason)
MANUAL_CHECK_REASONS = {
    STATUS_NOT_REGISTERED: "invoice but no registration (not matched)",
    STATUS_NO_CITY_TAX: "registered but no invoice (not matched)",
    STATUS_INVALID_DATA: "invalid data in the Meldeschein",
}


def room_sort_key(room):
    """Sort rooms as numbers ("9" before "10"), other values like "-" at the end."""
    if room.isdigit():
        return (0, int(room), room)
    return (1, 0, room)


def collect_differences(results_per_night):
    """Return the rooms with a difference, sorted by date and then by room."""
    differences = []

    for night, results in results_per_night.items():
        for result in results:
            if result["status"] == STATUS_DIFFERENCE:
                # Copy, so the results of processing are not changed
                row = dict(result)
                row["date"] = night
                differences.append(row)

    differences.sort(key=lambda row: (row["date"], room_sort_key(row["room"])))
    return differences


def format_difference_row(row):
    """Turn one difference into the 8 texts of a table row (also used for the CSV)."""
    return [
        f"{row['date']:%d.%m.%Y}",
        row["room"],
        row["surname"],
        str(row["charged_persons"]),
        str(row["correct_persons"]),
        format_chf(row["charged_amount"]),
        format_chf(row["correct_amount"]),
        format_difference(row["difference"]),
    ]


def print_table(columns, rows):
    """Print a table, every column as wide as its longest text."""
    widths = []
    for index, column in enumerate(columns):
        width = len(column)
        for row in rows:
            width = max(width, len(row[index]))
        widths.append(width)

    lines = [columns, ["-" * width for width in widths]] + rows
    for line in lines:
        texts = []
        for text, width in zip(line, widths):
            texts.append(text.ljust(width))
        # rstrip() removes the spaces after the last column
        print("  ".join(texts).rstrip())


def print_differences(differences):
    """Print the table of differences, or a message if there is none."""
    print("\nDIFFERENCES")

    if not differences:
        print("No differences found")
        return

    rows = []
    for difference in differences:
        rows.append(format_difference_row(difference))
    print_table(DIFFERENCE_COLUMNS, rows)


def ambiguous_reason(result, results):
    """Name all rooms with the same surname: "ambiguous: surname in rooms 214, 305"."""
    rooms = []
    for other in results:
        if other["status"] == STATUS_AMBIGUOUS and other["surname"] == result["surname"]:
            rooms.append(other["room"])

    rooms.sort(key=room_sort_key)
    return f"ambiguous: surname in rooms {', '.join(rooms)}"


def collect_manual_check(results_per_night, flags):
    """Return every room, guest and record that must be checked by hand.

    Rooms come from processing (ambiguous, not matched, invalid data),
    records come from the data validation (flags).
    """
    manual_check = []

    for night in sorted(results_per_night):
        results = results_per_night[night]
        for result in results:
            if result["status"] == STATUS_AMBIGUOUS:
                reason = ambiguous_reason(result, results)
            elif result["status"] in MANUAL_CHECK_REASONS:
                reason = MANUAL_CHECK_REASONS[result["status"]]
            else:
                continue
            manual_check.append({
                "date": f"{night:%d.%m.%Y}",
                "room": result["room"],
                "surname": result["surname"],
                "reason": reason,
            })

    # Unclear records have no date and no room, only a file and a line
    for flag in flags:
        manual_check.append({
            "date": "-",
            "room": "-",
            "surname": flag["surname"],
            "reason": f"{flag['file']} line {flag['line']}: {flag['reason']}",
        })

    return manual_check


def print_manual_check(manual_check):
    """Print everything that needs a manual check, or a message if there is none."""
    print("\nNEEDS MANUAL CHECK")

    if not manual_check:
        print("Nothing to check manually")
        return

    rows = []
    for entry in manual_check:
        rows.append([entry["date"], entry["room"], entry["surname"], entry["reason"]])
    print_table(MANUAL_CHECK_COLUMNS, rows)


def describe_period(results_per_night):
    """Title of the report: "the night of 08.10.2026" or "01.10.2026 - 07.10.2026"."""
    nights = sorted(results_per_night)

    if len(nights) == 1:
        return f"the night of {nights[0]:%d.%m.%Y}"
    return f"the period {nights[0]:%d.%m.%Y} - {nights[-1]:%d.%m.%Y}"


def show_report(results_per_night, flags):
    """Print the whole report: period, differences, manual check and statistics.

    results_per_night: {night (date): results of compare_all_rooms for that night}
    flags: unclear records from the data validation (US-2)
    Returns the differences, so they can be saved without computing them again.
    """
    title = f"City tax check for {describe_period(results_per_night)}"
    print()
    print("=" * len(title))
    print(title)
    print("=" * len(title))

    differences = collect_differences(results_per_night)
    print_differences(differences)
    print_manual_check(collect_manual_check(results_per_night, flags))
    print_statistics(results_per_night, flags)

    return differences


if __name__ == "__main__":
    from datetime import date

    results = [
        {"room": "220", "surname": "SCHMID", "charged_persons": 2, "correct_persons": 2,
         "charged_amount": 8.40, "correct_amount": 8.40, "difference": 0.0, "status": STATUS_OK},
        {"room": "101", "surname": "BRUNNER", "charged_persons": 2, "correct_persons": 3,
         "charged_amount": 8.40, "correct_amount": 12.60, "difference": 4.20, "status": STATUS_DIFFERENCE},
        {"room": "9", "surname": "FREI", "charged_persons": 2, "correct_persons": 1,
         "charged_amount": 8.40, "correct_amount": 4.20, "difference": -4.20, "status": STATUS_DIFFERENCE},
    ]
    results += [
        {"room": "214", "surname": "MUELLER", "status": STATUS_AMBIGUOUS},
        {"room": "305", "surname": "MUELLER", "status": STATUS_AMBIGUOUS},
        {"room": "-", "surname": "Weber", "status": STATUS_NO_CITY_TAX},
    ]
    flags = [
        {"file": "BSCT", "line": 11, "surname": "Rossi", "kind": FLAG_MISSING_VALUE,
         "reason": "departure missing"},
    ]
    # Example US-8: 1 difference, 4 rows to check by hand, then the statistics
    show_report({date(2026, 10, 8): results}, flags)

    # Edge case US-8: no differences and nothing unclear
    show_report({date(2026, 10, 8): results[:1]}, [])
