# Constants used by all parts of the program

CITY_TAX_RATE = 4.20  # CHF per taxable person per night (rate to confirm)

DATE_FORMAT = "%d.%m.%Y"  # dates in the files and in the questions: 26.09.2026

DATA_FOLDER = "data"
INPUT_FOLDER = "data/input"
CSV_FOLDER = "data/csv"
REPORTS_FOLDER = "reports"


# Status of a room after the comparison (key "status" of a result).
# Always use these names instead of typing the text: a typo in a name is an
# error at once, a typo in a text is a silent bug.
STATUS_OK = "ok"
STATUS_DIFFERENCE = "difference"
STATUS_AMBIGUOUS = "ambiguous"
STATUS_NOT_REGISTERED = "not registered"
STATUS_NO_CITY_TAX = "no city tax"
STATUS_INVALID_DATA = "invalid data"

ALL_STATUSES = [STATUS_OK, STATUS_DIFFERENCE, STATUS_AMBIGUOUS,
                STATUS_NOT_REGISTERED, STATUS_NO_CITY_TAX, STATUS_INVALID_DATA]

# Only these rooms have amounts, all others need a manual check first
COMPARED_STATUSES = (STATUS_OK, STATUS_DIFFERENCE)

# Kind of problem of an unclear record (key "kind" of a flag).
# The statistics group the flags by kind, the report shows the full reason.
FLAG_MISSING_VALUE = "missing value"
FLAG_INVALID_DATE = "invalid date"
FLAG_INVALID_NUMBER = "invalid number"
FLAG_NO_NIGHT = "departure not after arrival"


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