# US-1: Load the two lists
import csv
from pathlib import Path
from config import (BSCT_COLUMNS, BSCT_NEW_NAMES, DATA_FOLDER, MORPHE_COLUMNS,
                    MORPHE_NEW_NAMES)
from input_data.rename_columns import rename_columns


def find_csv_files(folder):
    """Return every .csv file in folder and its subfolders, sorted by path."""
    folder = Path(folder)
    if not folder.is_dir():
        return []

    csv_files = []
    # rglob("*") also looks inside the subfolders (data/csv, data/input, ...)
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() == ".csv":
            csv_files.append(path)

    return sorted(csv_files)


def ask_file_path(list_name):
    """Ask for a file until it points to an existing .csv file.

    The .csv files of the data folder are listed with a number, the user
    can type that number or any path. list_name is only used in the
    question (for example "BSCT"). Returns the path as a Path object.
    """
    csv_files = find_csv_files(DATA_FOLDER)

    if csv_files:
        print(f"\nCSV files in {DATA_FOLDER}/:")
        for number, path in enumerate(csv_files, start=1):
            print(f"  {number}) {path}")
        question = f"{list_name} file (number or path): "
    else:
        question = f"Path to the {list_name} file : "

    while True:
        text = input(question).strip()

        # A number picks a file from the list
        if text.isdigit() and csv_files:
            number = int(text)
            if 1 <= number <= len(csv_files):
                return csv_files[number - 1]
            print(f"{text}: please enter a number from 1 to {len(csv_files)} or a path")
            continue

        path = Path(text)

        # lower() so that BSCT.CSV is accepted as well
        if path.suffix.lower() != ".csv":
            print("Only .csv files are supported")
        elif not path.is_file():
            print(f"File not found: {path}")
        else:
            return path


def read_csv_file(path, required_columns=()):
    """Read a ';' separated CSV file.

    Returns a list of dictionaries, one per row (the keys are the column
    names from the first line). Raises ValueError if the separator is
    wrong or if a required column is missing.
    """
    # newline="" is required by the csv module, utf-8 keeps umlauts like ü
    # utf-8-sig also removes the invisible BOM that Excel writes at the start
    # of a file (otherwise the first column is "\ufeffName" and not "Name")
    with open(path, mode="r", encoding="utf-8-sig", newline="") as infile:
        # restval="": a row with fewer values than the header gets "" and
        # not None, so the validation can still call .strip() on every value
        reader = csv.DictReader(infile, delimiter=";", restval="")

        # With a wrong separator the whole header becomes ONE column
        # (an empty file has no header at all)
        if reader.fieldnames is None or len(reader.fieldnames) < 2:
            raise ValueError("Wrong separator, expected ';'")

        # Collect every required column that is not in the file,
        # so the error message can name all of them at once
        missing = []
        for column in required_columns:
            if column not in reader.fieldnames:
                missing.append(column)

        if missing:
            raise ValueError(f"Missing columns: {', '.join(missing)}")

        # Must happen inside "with": the file is closed after this block
        rows = list(reader)
    return rows


def load_list(list_name, required_columns=()):
    """Ask for a path and load the file, until a file loads without error.

    On a problem (wrong separator, missing columns, file cannot be opened)
    the file name and the problem are shown and the path is asked again.
    """
    while True:
        path = ask_file_path(list_name)
        try:
            rows = read_csv_file(path, required_columns)
        except (ValueError, OSError) as error:
            print(f"{path.name}: {error}")
        else:
            # Only reached if no error happened
            return rows


def load_both_lists():
    """Load the BSCT and the Morphe list, one after the other.

    Returns (bsct, morphe). It only returns when both files are loaded,
    so the check never starts with one list missing.
    The columns are renamed right away (Name -> surname, Anreise -> arrival,
    ...), so the rest of the program only uses the names of config.py.
    """
    bsct = rename_columns(load_list("BSCT", BSCT_COLUMNS), BSCT_NEW_NAMES)
    print(f"BSCT loaded: {len(bsct)} rows")
    morphe = rename_columns(load_list("Morphe", MORPHE_COLUMNS), MORPHE_NEW_NAMES)
    print(f"Morphe loaded: {len(morphe)} rows")
    return bsct, morphe


# Quick manual test: python -m input_data.load_files
if __name__ == "__main__":
    bsct, morphe = load_both_lists()
    print(bsct[0])
    print(morphe[0])
