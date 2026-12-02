# US-8: Display the report of differences

from output.check_statistics import format_chf, format_difference

DIFFERENCE_COLUMNS = ["Date", "Room", "Surname", "Persons Charged", "Correct Persons",
                      "Amount Charged", "Correct Amount", "Difference"]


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
            if result["status"] == "difference":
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


def print_manual_check(manual_check):
    pass


if __name__ == "__main__":
    from datetime import date

    results = [
        {"room": "220", "surname": "SCHMID", "charged_persons": 2, "correct_persons": 2,
         "charged_amount": 8.40, "correct_amount": 8.40, "difference": 0.0, "status": "ok"},
        {"room": "101", "surname": "BRUNNER", "charged_persons": 2, "correct_persons": 3,
         "charged_amount": 8.40, "correct_amount": 12.60, "difference": 4.20, "status": "difference"},
        {"room": "9", "surname": "FREI", "charged_persons": 2, "correct_persons": 1,
         "charged_amount": 8.40, "correct_amount": 4.20, "difference": -4.20, "status": "difference"},
    ]
    print_differences(collect_differences({date(2026, 10, 8): results}))
    print_differences([])
