# Roadmap step 1: convert the Excel exports into CSV files
#
# BSCT.xlsx and Morphe.xlsx are put into data/input. They are converted into
# data/csv/BSCT.csv and data/csv/Morphe.csv, which are then loaded (US-1).
from pathlib import Path

from config import CSV_FOLDER, INPUT_FOLDER

# Row (0-based) where the column names are, for each Excel file
HEADER_ROWS = {
    "BSCT": 4,
    "Morphe": 1,
}


def excel_to_csv(excel_file, csv_file, header_row):
    """Convert one Excel export into a ';' CSV file."""
    # Imported here and not at the top: only the conversion needs pandas,
    # so the check itself also runs on a computer without pandas
    import pandas as pd

    # dtype=str keeps values as written in Excel (e.g. room "001" stays "001")
    df = pd.read_excel(excel_file, header=header_row, dtype=str)

    # Column names in Morphe have trailing spaces ("ROOMS     ")
    df.columns = df.columns.str.strip()

    # Morphe: keep only the rooms, stop at the "Total" row (statistics below)
    if "Name" in df.columns:
        total_rows = df.index[df["Name"].str.strip() == "Total"]
        if len(total_rows) > 0:
            df = df.loc[: total_rows[0] - 1]

    # Remove empty columns/rows (merged cells in Excel leave empty columns)
    df = df.dropna(axis="columns", how="all")
    df = df.dropna(axis="index", how="all")

    # sep=";" because load_files reads ';' files (names can contain commas)
    df.to_csv(csv_file, sep=";", index=False)


def needs_conversion(excel_file, csv_file):
    """True if there is an Excel file and its CSV is missing or older."""
    if not excel_file.is_file():
        return False
    if not csv_file.is_file():
        return True
    # st_mtime is the time of the last change: a newer export must be converted
    return excel_file.stat().st_mtime > csv_file.stat().st_mtime


def convert_exports(input_folder=INPUT_FOLDER, csv_folder=CSV_FOLDER):
    """Convert every new Excel export of input_folder into csv_folder.

    A CSV file that is newer than its Excel file is kept as it is.
    A problem (pandas missing, file cannot be read) is shown, but does not
    stop the program: the user can still choose an existing CSV file.
    """
    input_folder = Path(input_folder)
    csv_folder = Path(csv_folder)

    for name, header_row in HEADER_ROWS.items():
        excel_file = input_folder / f"{name}.xlsx"
        csv_file = csv_folder / f"{name}.csv"

        if not needs_conversion(excel_file, csv_file):
            continue

        try:
            csv_folder.mkdir(parents=True, exist_ok=True)
            excel_to_csv(excel_file, csv_file, header_row)
        except ImportError:
            print(f"{excel_file.name} not converted: pandas and openpyxl are not "
                  f"installed (pip install -r requirements.txt)")
        # Exception: pandas can raise many different errors on a broken file
        except Exception as error:
            print(f"{excel_file.name} not converted: {error}")
        else:
            print(f"{excel_file} converted to {csv_file}")


# Quick manual test: python -m input_data.convert_excel
if __name__ == "__main__":
    convert_exports()
