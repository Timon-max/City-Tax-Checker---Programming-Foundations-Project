# US-9: Save the report to a file

import csv
from pathlib import Path

from output.show_report import DIFFERENCE_COLUMNS, format_difference_row


def make_file_name(start, end, now):
    """city_tax_report_<check date>_<YYYYMMDD_HHMMSS>.csv

    For a period both dates are in the name: city_tax_report_<start>_<end>_...
    """
    dates = f"{start:%Y%m%d}"
    if end is not None and end != start:
        dates += f"_{end:%Y%m%d}"

    return f"city_tax_report_{dates}_{now:%Y%m%d_%H%M%S}.csv"


def open_new_file(folder, file_name):
    """Open a new file in folder, add _2, _3, ... if the name is already taken.

    Mode "x" only creates a file, it raises FileExistsError instead of
    overwriting, so an existing report is never changed.
    """
    path = folder / file_name
    number = 2

    while True:
        try:
            # newline="" is required by the csv module
            return path, open(path, mode="x", encoding="utf-8", newline="")
        except FileExistsError:
            path = folder / f"{Path(file_name).stem}_{number}.csv"
            number += 1


def write_report_file(differences, folder, file_name):
    """Write the table of differences as a ';' CSV file and return its path."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    path, outfile = open_new_file(folder, file_name)

    try:
        with outfile:
            writer = csv.writer(outfile, delimiter=";")
            writer.writerow(DIFFERENCE_COLUMNS)
            for difference in differences:
                writer.writerow(format_difference_row(difference))
    except OSError:
        # Do not leave a half written report behind (disk full, ...)
        path.unlink(missing_ok=True)
        raise

    return path


def save_report(results, check_night):
    pass


if __name__ == "__main__":
    from datetime import date, datetime

    differences = [
        {"date": date(2026, 10, 8), "room": "101", "surname": "BRUNNER",
         "charged_persons": 2, "correct_persons": 3, "charged_amount": 8.40,
         "correct_amount": 12.60, "difference": 4.20},
    ]
    now = datetime(2026, 10, 8, 14, 30, 22)
    file_name = make_file_name(date(2026, 10, 8), None, now)
    print(file_name)
    print(make_file_name(date(2026, 10, 1), date(2026, 10, 7), now))

    # Saved twice in the same second: the second file gets _2, the first is unchanged
    print(write_report_file(differences, "reports", file_name))
    print(write_report_file(differences, "reports", file_name))
