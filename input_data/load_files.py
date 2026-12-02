# US-1: Load the two lists
import csv
from pathlib import Path
from config import BSCT_COLUMNS, MORPHE_COLUMNS


def ask_file_path(list_name):
    """Ask for a file path until it points to an existing .csv file.

    list_name is only used in the question (for example "BSCT").
    Returns the path as a Path object.
    """
    while True:
        text = input(f"Path to the {list_name} file : ").strip()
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
    with open(path, mode="r", encoding="utf-8", newline="") as infile:
        reader = csv.DictReader(infile, delimiter=";")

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
    """
    bsct = load_list("BSCT", BSCT_COLUMNS)
    print(f"BSCT loaded: {len(bsct)} rows")
    morphe = load_list("Morphe", MORPHE_COLUMNS)
    print(f"Morphe loaded: {len(morphe)} rows")
    return bsct, morphe


# Quick manual test: python -m input_data.load_files
if __name__ == "__main__":
    bsct, morphe = load_both_lists()
    print(bsct[0])
    print(morphe[0])
