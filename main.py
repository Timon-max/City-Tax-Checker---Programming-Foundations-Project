from pathlib import Path

from config import BSCT_NEW_NAMES, CSV_FOLDER, INPUT_FOLDER, MORPHE_NEW_NAMES
from input_data.load_files import load_both_lists
from input_data.select_night import ask_check_night, keep_guests_staying
from input_data.validate_data import validate_guests, validate_invoices
from output.save_report import save_report
from output.show_report import show_report
from processing.compare_tax import compare_all_rooms
from processing.match_guests import merge_invoices_per_room
from processing.rename_columns import rename_columns

INPUT_DIR = Path(INPUT_FOLDER)
OUTPUT_DIR = Path(CSV_FOLDER)

# Row (0-based) where the column names are, for each Excel file
HEADER_ROWS = {
    "BSCT": 4,
    "Morphe": 1,
}


def excel_to_csv(excel_file: Path, header_row: int) -> Path:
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

    csv_file = OUTPUT_DIR / f"{excel_file.stem}.csv"
    # sep=";" because load_files reads ';' files (names can contain commas)
    df.to_csv(csv_file, sep=";", index=False)
    return csv_file


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for name, header_row in HEADER_ROWS.items():
        excel_file = INPUT_DIR / f"{name}.xlsx"
        csv_file = excel_to_csv(excel_file, header_row)
        print(f"{excel_file} -> {csv_file}")


def run_check():
    """Run the city tax check from loading the lists to the results."""
    bsct, morphe = load_both_lists()
    valid_guests, guest_flags = validate_guests(bsct)
    valid_invoices, invoice_flags = validate_invoices(morphe)

    night = ask_check_night(valid_guests)
    staying = keep_guests_staying(valid_guests, night)

    guests = rename_columns(staying, BSCT_NEW_NAMES)
    invoices = rename_columns(valid_invoices, MORPHE_NEW_NAMES)

    rooms = merge_invoices_per_room(invoices)
    results = compare_all_rooms(rooms, guests)

    # One night is checked, so the report gets the results of this night only
    differences = show_report({night: results}, guest_flags + invoice_flags)
    save_report(differences, night)


if __name__ == "__main__":
    run_check()
