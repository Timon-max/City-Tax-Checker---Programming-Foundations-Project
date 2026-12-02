# US-9: Save the report to a file

import csv
from datetime import datetime
from pathlib import Path

from config import REPORTS_FOLDER
from output.show_report import DIFFERENCE_COLUMNS, format_difference_row
from start_screen import ask_yes_no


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


def describe_error(error):
    """Short reason of an OSError: PermissionError -> "permission denied"."""
    # strerror is the text of the system ("Permission denied", "No space left on device")
    if error.strerror:
        return error.strerror.lower()
    return str(error)


def ask_try_again():
    """Ask "1) Try again  2) Back to menu", return True for 1 and False for 2."""
    while True:
        choice = input("1) Try again  2) Back to menu: ").strip()
        if choice == "1":
            return True
        if choice == "2":
            return False
        print("Please enter 1 or 2")


def save_report(differences, start, end=None):
    """Ask if the report should be saved and save it in the reports folder.

    Returns the path of the saved file, or None if it was not saved.
    A failed save never stops the program: the report stays on the screen.
    """
    if not ask_yes_no("Do you want to save the report? (yes/no): "):
        return None

    while True:
        file_name = make_file_name(start, end, datetime.now())
        try:
            path = write_report_file(differences, REPORTS_FOLDER, file_name)
        except OSError as error:
            print(f"Report could not be saved: {describe_error(error)}")
            if not ask_try_again():
                return None
        else:
            print(f"Report saved to {path}")
            return path


if __name__ == "__main__":
    from datetime import date

    differences = [
        {"date": date(2026, 10, 8), "room": "101", "surname": "BRUNNER",
         "charged_persons": 2, "correct_persons": 3, "charged_amount": 8.40,
         "correct_amount": 12.60, "difference": 4.20},
    ]
    now = datetime(2026, 10, 8, 14, 30, 22)
    file_name = make_file_name(date(2026, 10, 8), None, now)
    print(file_name)
    print(make_file_name(date(2026, 10, 1), date(2026, 10, 7), now))

    # Edge case 1: saved twice in the same second, the second file gets _2
    print(write_report_file(differences, REPORTS_FOLDER, file_name))
    print(write_report_file(differences, REPORTS_FOLDER, file_name))

    # Whole question: try with "yes", or make reports/ read-only to see the error
    save_report(differences, date(2026, 10, 8))
