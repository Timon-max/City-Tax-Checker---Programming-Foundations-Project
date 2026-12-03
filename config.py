# Constants used by all parts of the program

CITY_TAX_RATE = 4.20  # CHF per taxable person per night (rate to confirm)

DATE_FORMAT = "%d.%m.%Y"  # dates in the files and in the questions: 26.09.2026

DATA_FOLDER = "data"
INPUT_FOLDER = "data/input"
CSV_FOLDER = "data/csv"
REPORTS_FOLDER = "reports"


# Columns that must exist in the exported files
BSCT_COLUMNS = ["Name", "Anreise", "Abreise", "Betrag"]
MORPHE_COLUMNS = ["Room:", "Nbp", "Name", "CITY TAX"]

# Column name in the file -> name used in the rest of the program
# (the columns are renamed right after loading, see input_data/load_files.py)
BSCT_NEW_NAMES = {
    "Name": "surname",
    "Anreise": "arrival",
    "Abreise": "departure",
    "Betrag": "stay_amount",
}
MORPHE_NEW_NAMES = {
    "Room:": "room",
    "Nbp": "persons",
    "Name": "surname",
    "CITY TAX": "city_tax",
}