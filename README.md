# 🏨 City Tax Checker

> Programming Foundations group project · FHNW BIT PTE26

A console app that helps hotel receptionists compare two lists and find city tax that was charged for the wrong number of people.

## 🧩 Problem statement

Hotel receptionists experience city tax lists that do not match the guests who actually stayed, during the daily city tax check in the hotel's older booking system (PMS), resulting in a slow manual comparison every day and city tax that is charged for the wrong number of people.

### Why this happens

The reception has to compare two lists every day:

| | List 1: Morphe | List 2: BSCT |
|---|---|---|
| **What it is** | Daily charges report from the PMS | Guest registration forms |
| **City tax** | Per day | Total for the whole stay |
| **Persons** | As booked, adults and children not told apart | Real guests, with date of birth |
| **Children under 12** | Not recognised, must be checked by hand | Recognised automatically |

* Guests often arrive differently from how they booked (booked 2 adults, arrive alone or with a child).
* The two lists share no unique ID. List 1 has the room number and the surname, the Meldeschein has surname, first name and date of birth, but no room number. The surname is the only common field, and surnames are not always unique (two different "Müller" can stay on the same night).
* One list is per day and the other per stay, so the numbers never look the same.
* Some stays create two invoices, one for the guest and one for the company that pays (for example Booking.com). Both invoices carry the same room number and surname, the company invoice with a leading `** `.

### Example

A family books for 2 adults and 2 children, 2 nights. On arrival one child turns out to be 13, so 3 people must pay city tax.

| | List 1 says | Correct | App reports |
|---|---:|---:|---|
| **Taxable persons** | 2 | 3 | Change 2 to 3 |
| **City tax per night** | 8.40 | 12.60 | Difference 4.20 per night |
| **City tax for the stay** | 16.80 | 25.20 | 8.40 missing in total |

## ⚙️ What the app does

| Step | Description |
|---|---|
| 📥 **Input** | The two exported lists (Morphe charges and BSCT registrations) as CSV files and the night to check. |
| 🔄 **Processing** | Match guests by surname, count taxable persons per night, compare charged and correct city tax per room and night. |
| 📤 **Output** | A list of differences and the values to correct, statistics about the check, saved as a file. |

## 📄 Input files

The two lists are exported as Excel files (`MORPHE.xlsx`, `BSCT.xlsx`) and converted to **CSV** before loading. The loading reads CSV files only. PDF and image files are not supported.

### General format

| Rule | Value |
|---|---|
| File type | `.csv`, UTF-8 encoding |
| Separator | Semicolon `;` (names and company names can contain commas) |
| Header row | Required, first line, column names exactly as below (order does not matter) |
| Date format | `DD.MM.YYYY`, for example `08.10.2026` |
| Amounts | Decimal point, in CHF, for example `8.4` or `25.20` |
| Person counts | Whole numbers ≥ 0 |
| Matching key | Surname, there is no shared unique ID (see [Known limitation](#known-limitation-matching-by-surname)) |

### List 1: `Morphe.csv` (one row per charge)

Daily charges report from Morphe, converted from `MORPHE.xlsx`. The report covers **one night**. The date is not in the CSV, so the user must load the report of the night they want to check. Only the columns below are used, all other columns are ignored.

| Column | Type | Description |
|---|---|---|
| `Room:` | text | Room number, leading zeros are kept (`001`) |
| `Nbp` | whole number | Number of persons charged (children under 12 are counted too) |
| `Name` | text | Surname of the booking guest (starts with `** ` on a company invoice) |
| `CITY TAX` | amount | City tax charged for this night in CHF. May be empty, which is counted as `0` |


```csv
Room:;Nbp;Name;CITY TAX
001;2;BRUNNER;8.4
002;2;MÜLLER;8.4
003;1;MÜLLER;4.2
004;1;SCHMID;4.2
004;0;** SCHMID;4.2
006;1;ROSSI;4.2
```

### List 2: `BSCT.csv` (one row per Meldeschein)

Guest registrations, created by thisisbasel.ch from the Morphe report and converted from `BSCT.xlsx`. One row is one Meldeschein: the guest named on it, with all persons of the booking. The date in the header of the Excel file is the export date and is not used. Only the columns below are used, all other columns (for example `Vorname`, `Geburtsdatum`, `Anzahl Personen`) are ignored.

| Column | Type | Description |
|---|---|---|
| `Name` | text | Surname of the guest on the Meldeschein |
| `Anreise` | date | Arrival date (`DD.MM.YYYY`) |
| `Abreise` | date | Departure date (`DD.MM.YYYY`), the departure day itself is not a night |
| `Betrag` | amount | City tax for the **whole stay** in CHF (taxable persons × nights × 4.20) |

```csv
Name;Anreise;Abreise;Betrag
BRUNNER;26.09.2026;28.09.2026;25.2
MÜLLER;25.09.2026;27.09.2026;16.8
MÜLLER;26.09.2026;27.09.2026;4.2
SCHMID;26.09.2026;27.09.2026;8.4
WEBER;26.09.2026;27.09.2026;4.2
ROSSI;26.09.2026;29.09.2026;12.6
```

All names and numbers above are fictional.

### Expected result for 26.09.2026

| Guest | What the app finds |
|---|---|
| Brunner, room 001 | Difference: charged 2 persons (8.40), correct 3 persons (12.60), difference +4.20 |
| Müller, rooms 002 and 003 | Manual check: surname in two rooms, flagged "ambiguous" and not calculated |
| Schmid, room 004 | Correct, not listed. Guest invoice (4.20) and company invoice (4.20) are added up to 8.40, which is 2 persons |
| Rossi, room 006 | Correct, not listed. 12.60 for 3 nights is 1 person, as charged |
| Weber | Manual check: registered in List 2 but no room with city tax in List 1 ("no city tax") |

## 📐 Calculation rules

| Rule | Definition |
|---|---|
| **Unit of comparison** | One room on one night. |
| **Charged** | `city_tax` of all invoices of the room, added up (for example guest invoice and company invoice). |
| **Nights** | Departure date minus arrival date. |
| **Taxable persons** | Per Meldeschein: city tax of the whole stay ÷ nights ÷ 4.20, rounded to a whole number. Children under 12 are already left out of the Meldeschein amount. |
| **Correct** | Taxable persons of all Meldescheine matched to the room × 4.20 CHF. |
| **Difference** | Correct minus charged. Positive: too little was charged. Negative: too much. |
| **Rate** | 4.20 CHF per taxable person per night *(assumption, rate to confirm)*. |

The processing assumes that it receives the invoices of one night and only the guests who stay that night (User Story 3).

## 🎓 Course requirements

| Requirement | How the app meets it |
|---|---|
| **Interactive (console)** | Runs in the terminal, the user enters the files and the check date, and picks options from a menu. |
| **Data validation** | Checks that files exist, columns are complete, dates are real dates in `DD.MM.YYYY`, person counts are whole numbers, amounts are valid numbers, inputs are valid, and who is 12 or older. |
| **File processing** | Reads the two CSV lists and writes a report of differences, corrections and statistics. |

## 🎯 Scope

| ✅ In scope | ❌ Out of scope |
|---|---|
| Compare the two exported CSV lists | No connection to the hotel's PMS |
| Calculate the correct city tax per room and night | No automatic correction of the data |
| List every difference and the fix | No graphical interface |
| Statistics per day, week and month for the selected period | No PDF, Excel or image input |
| Match guests by surname, after adding up split invoices of the same room into one charge | No automatic matching of guests with the same surname: they are flagged "ambiguous" for manual checking and the check continues |

### Known limitation: matching by surname

The two lists have no shared unique ID (List 1 has no Meldeschein number, the Meldeschein has no room number), and List 1 only contains the surname. The app therefore matches guests by surname only. If the same surname appears in more than one room, the app cannot tell the guests apart: it flags them as "ambiguous", leaves them for manual checking and continues with all other guests. A shared ID (for example the room or booking number in both exports) would solve this, but is out of scope. The app also assumes that all guests of a room are registered under the surname of the booking guest. The example files use unique surnames, plus one deliberate duplicate (`MÜLLER` in rooms 214 and 305) to test the flag.

## 🗂️ Project structure

The program is split into three packages, one per owner (Input, Processing, Output). Each person works in their own folder, so our commits do not touch the same files. The program flow is described in [Program Flow.md](Program%20Flow.md).

```
City-Tax-Checker/
├── main.py                  # starts the program, calls every step in order
├── config.py                # constants: city tax rate, folders
├── start_screen.py          # start screen, menu, yes/no questions
├── input_data/              # Cristian (US-1 to US-3)
│   ├── __init__.py
│   ├── convert_excel.py     # Excel export -> CSV (roadmap step 1, Noah's code)
│   ├── load_files.py        # US-1 ask for the paths, read the CSV files
│   ├── rename_columns.py    # file column names -> names used in the program
│   ├── validate_data.py     # US-2 check every row, flag unclear data
│   └── select_night.py      # US-3 ask for the night, remove today's check-outs
├── processing/              # Timon (US-4 to US-6)
│   ├── __init__.py
│   ├── match_guests.py      # US-4 clean surnames, one charge per room, match by surname
│   ├── count_guests.py      # US-5 nights and taxable persons
│   └── compare_tax.py       # US-6 charged vs correct per room
├── output/                  # Noah (US-7 to US-9)
│   ├── __init__.py
│   ├── check_statistics.py  # US-7 totals and counts
│   ├── show_report.py       # US-8 print the tables
│   └── save_report.py       # US-9 save the report as CSV
├── data/                    # real exports, never committed (.gitignore)
└── reports/                 # saved reports, never committed (.gitignore)
```

### Automated tests

The `tests/` folder checks every user story with fake data (the test cases of the tables below, plus the edge cases of the validation and the Excel conversion). Run them from the project folder:

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

### Shared data

The packages pass the data to each other as **lists of dictionaries** (one dictionary per row). Everyone uses these keys, so the parts fit together:

| Data | Made by | Keys |
|---|---|---|
| Guest (BSCT) | `input_data` | `surname`, `first_name`, `arrival`, `departure`, `persons`, `stay_amount` |
| Invoice (Morphe) | `input_data` | `room`, `surname`, `persons`, `city_tax` |
| Flag | all | `file`, `line`, `surname`, `reason` |
| Result per room | `processing` | `room`, `surname`, `charged_persons`, `correct_persons`, `charged_amount`, `correct_amount`, `difference`, `status` |

`status` is one of `ok`, `difference`, `ambiguous`, `not registered`, `no city tax`, `invalid data`.

Only `ok` and `difference` rows have all keys. All other rows have `room`, `surname` and `status`. For `no city tax` the room is `-`.

## 🔒 Data

This repository contains **no real guest data**. All tests use a small fake dataset.

## 📋 User stories

| Area | Stories | Owner |
|---|---|---|
| [Input](#input-owner-cristian) | 1, 2, 3 | Cristian |
| [Processing](#processing-owner-timon) | 4, 5, 6 | Timon |
| [Output](#output-owner-noah) | 7, 8, 9 | Noah |

---

### Input (owner: Cristian)

#### User Story 1: Load the two lists

As a hotel receptionist, I want the application to load the Morphe and BSCT CSV files, so that I can start the daily city tax check without entering the data manually.

**Acceptance criteria**

1. The application asks the user to enter the path of the Morphe file and of the BSCT file.
2. The application checks that both files exist, have the `.csv` extension and can be opened.
3. The application reads both files as UTF-8 with `;` as separator and the first line as header (see [Input files](#-input-files)).
4. If a file is missing, has the wrong extension or cannot be opened, the application displays a clear error message naming the file and asks for the path again.
5. If the header does not contain `;`, the application displays `Wrong separator, expected ';'`.
6. The comparison does not start until both files have been loaded successfully.
7. The original input files are not modified.

**Example:** Given the valid files `Morphe.csv` and `BSCT.csv` from the [examples](#-input-files), when the user enters both paths, then both files are loaded and the application continues with the data validation.

**Edge case:** Given the user enters `BSCT.xlsx`, when the file is checked, then the application displays `Only .csv files are supported` and asks for the path again.

#### User Story 2: Validate input data and handle missing guest information

As a hotel receptionist, I want the application to validate the data in both lists and identify missing guest information, so that incorrect or incomplete data does not lead to an incorrect city tax calculation.

**Acceptance criteria**

1. The application checks that all required columns of both files are present (see [Input files](#-input-files)). If a column is missing, the file is rejected and the missing column is named.
2. Every row must have a surname. List 1 rows must also have a room number.
3. All dates must be valid dates in `DD.MM.YYYY` format.
4. In List 2, the departure date must be after the arrival date.
5. `persons` must be a whole number ≥ 0, `amount` must be a number ≥ 0 with at most 2 decimals.
6. If the date of birth is missing or invalid, the guest is flagged for manual checking and still processed (counted as taxable, see User Story 5).
7. Any other invalid row (missing surname or room number, invalid date, invalid number) is flagged as invalid and is not used to calculate the city tax.
8. Every flag names the file, the line number, the surname (if present) and the reason.
9. Invalid rows do not stop the check, the other rows are processed. All flags appear in the report as "unclear data" (User Stories 7 and 8).
10. The application does not silently make assumptions about missing information.

**Example:** Given the List 2 row `Brunner;Hans;02.05.1986;08.10.2026;10.10.2026`, when the input is validated, then the guest can be processed.

**Edge case:** Given the List 2 row `Rossi;Marco;;08.10.2026;11.10.2026`, when the input is validated, then the application flags `meldeschein.csv line 11, Rossi: date of birth missing` for manual checking instead of treating the row as invalid.

#### User Story 3: Select the check date or period

As a hotel receptionist, I want to select the date or the period to be checked, so that the application only processes the records that belong to that check.

**Acceptance criteria**

1. The application asks for a start date and an optional end date in `DD.MM.YYYY` format. If the end date is left empty, only the start date is checked.
2. The application validates that both dates are real dates and that the end date is not before the start date.
3. The period is at most 31 days.
4. From List 1, only rows with `charge_type = CITY_TAX` and a `date` inside the period are selected.
5. From List 2, only guests who stay at least one night inside the period are selected (`arrival ≤ D < departure`).
6. The selected period and the number of selected rows from each list are shown to the user before processing starts.
7. If no rows are selected from one of the lists, the application shows a warning and asks whether to continue or enter another date.
8. If an invalid date is entered, the application displays a clear error message and asks again. It never assumes a date.

**Example:** Given the [example files](#-input-files) and the check date `08.10.2026` with an empty end date, when the records are selected, then 6 `CITY_TAX` rows from List 1 (the breakfast row and the 09.10.2026 row are ignored) and 10 guests from List 2 are selected.

**Edge case:** Given the user enters `31.09.2026`, when the date is validated, then the application displays `31.09.2026 is not a valid date` and asks again.

---

### Processing (owner: Timon)

#### User Story 4: Match guests across both lists

As a hotel receptionist, I want the app to link each city tax charge in List 1 to the matching guest in the Meldeschein, so that I spend less time on the daily check and guests the app cannot tell apart are shown to me instead of being guessed.

**Acceptance criteria**

1. Before matching, List 1 rows with the same room number and surname (for example a guest invoice and a company invoice) are added up into one charge per room.
2. Surnames in both lists are normalised before matching: upper case, spaces trimmed, a leading `** ` removed, accents removed (`Müller` = `MUELLER`).
3. Guests are matched by surname only, because the two lists have no shared unique ID (see Known limitation).
4. If the same surname appears in more than one room, all affected entries are flagged "ambiguous", left out of the calculation and listed for manual checking.
5. The check does not stop at an ambiguous entry: all other guests are still matched and calculated.
6. A guest found in only one list is reported, not skipped: `not registered` (charged but no Meldeschein) or `no city tax` (Meldeschein but no charge).

**Example:** Given room 220 with the two List 1 rows `** SCHMID` (1 person, 4.20) and `SCHMID` (1 person, 4.20) on 08.10.2026, and the Meldeschein guests `Schmid Laura` and `Schmid Jonas`, when the lists are matched, then both rows are added up into one charge for room 220 (2 persons, 8.40) and linked to both guests.

**Edge case:** Given `MÜLLER` in rooms 214 and 305 of List 1 and the Meldeschein guests `Müller Peter` and `Müller Eva`, when the lists are matched, then rooms 214 and 305 both get the status `ambiguous` and the app continues with all other guests.

#### User Story 5: Count taxable guests

As a hotel receptionist, I want the app to work out how many guests are taxable from the Meldeschein amount, so that I no longer have to check children's ages by hand.

**Acceptance criteria**

1. The number of nights is the departure date minus the arrival date.
2. Taxable persons = city tax of the whole stay ÷ nights ÷ 4.20, rounded to a whole number.
3. The app adds up the taxable persons of all Meldescheine matched to a room (User Story 4).
4. If a Meldeschein has 0 or fewer nights, an invalid date or an invalid amount, its room gets the status `invalid data` and the check continues with all other rooms.

**Example:** Given a Meldeschein with arrival 08.10.2026, departure 11.10.2026 and 25.20 CHF for the stay, when taxable persons are counted, then the result is 2.

**Edge case:** Given a Meldeschein where arrival and departure are both 08.10.2026, then the room is reported as `invalid data` and the app does not stop.

#### User Story 6: Compare charged and correct city tax per room

As a hotel receptionist, I want the app to compare, for every room, what was charged with the correct amount, so that guests are charged city tax for the right number of people.

**Acceptance criteria**

1. The comparison is done per room, following the [calculation rules](#-calculation-rules).
2. Correct amount = taxable persons × 4.20 CHF *(assumption, rate to confirm)*. Difference = correct amount minus charged amount, rounded to 2 decimals.
3. A room with difference 0 gets the status `ok`, otherwise `difference`.
4. For every compared room the app returns room, surname, persons charged, correct persons, amount charged, correct amount, difference and status.
5. Rooms that cannot be compared are listed with a status for manual checking: `ambiguous`, `not registered` or `invalid data`.
6. Meldescheine whose surname is in no room are listed with the status `no city tax`.

**Example:** Given room 101 (Brunner) charged for 1 person (4.20) and a Meldeschein for 2 taxable persons, when the room is compared, then the result is: correct persons 2, correct amount 8.40, difference 4.20, status `difference`.

**Edge case:** Given room 220 (Schmid) charged by two invoices of 1 person each (4.20 + 4.20) and a Meldeschein for 2 persons, then the charges are added up to 8.40 and the status is `ok`.

#### 🧪 Test cases (processing)

Automated in `tests/test_processing.py` (`test_case_1_...` to `test_case_7_...`). Run from the project folder:

```bash
.venv/bin/python -m pytest tests/test_processing.py
```

| # | Type | Given | When | Then | Result |
|---|---|---|---|---|---|
| 1 | Representative | Room 101 charged 4.20, Meldeschein for 2 persons | comparison runs | `difference` (+4.20) | passed |
| 2 | Representative | Room 410 charged 4.20, Meldeschein for 1 person | comparison runs | `ok` | passed |
| 3 | Edge | Room 220 with a guest and a company invoice (4.20 + 4.20), Meldeschein for 2 persons | comparison runs | `ok` | passed |
| 4 | Edge | Surname MÜLLER in rooms 214 and 305 | comparison runs | both rooms `ambiguous` | passed |
| 5 | Edge | Room 603 charged, no Meldeschein with that surname | comparison runs | `not registered` | passed |
| 6 | Edge | Meldeschein for Weber, no invoice with that surname | comparison runs | `no city tax` | passed |
| 7 | Invalid | Room 502, arrival and departure on the same day | comparison runs | `invalid data`, all other rooms still listed | passed |

Last run: 03.12.2026.

---

### Output (owner: Noah)

#### User Story 7: Show statistics about the check

As a hotel receptionist, I want to see statistics about the checked period, such as how much city tax was charged and should have been charged per day, week and month and how much data was unclear, so that I can see how big the problem is and report it to my manager.

**Acceptance criteria**

1. After processing, the app shows a statistics section with:
   * number of rooms checked, correct, with a difference, ambiguous, and guests not matched,
   * number of unclear records, grouped by reason (missing date of birth, invalid row, amount does not match persons),
   * total city tax charged, total correct city tax and total difference for the period.
2. The app shows the charged, correct and difference totals **per day** for every day of the selected period.
3. If the period covers more than one day, the app also shows the totals **per week** (Monday to Sunday) and **per calendar month**. Weeks or months that are only partly inside the period are marked `(partial)`.
4. The app shows the share of checked rooms with a difference as a percentage with 1 decimal.
5. All amounts are shown in CHF with exactly 2 decimals.
6. Amount totals only include matched rooms. Ambiguous rooms and not matched guests are counted, but their amounts are not added, because they need a manual check first.
7. The numbers in the statistics are consistent with the list of differences (the total difference equals the sum of all listed differences).

**Example:** Given the [example files](#-input-files) and the check date 08.10.2026, when the statistics are shown, then the user sees `Rooms checked: 3, correct: 2, with difference: 1, ambiguous: 2, guests not matched: 1`, `Unclear data: 1 (missing date of birth: 1)`, `Charged: 21.00, Correct: 25.20, Difference: +4.20` and `Rooms with a difference: 33.3 %`.

**Edge case:** Given the period 28.09.2026 to 04.10.2026, then the weekly totals show one full week (28.09–04.10) and the monthly totals show `September 2026 (partial)` and `October 2026 (partial)`.

#### User Story 8: Display the report of differences to the user

As a hotel receptionist, I want to see a clear, organized report of all differences between the two lists, so that I can quickly understand what needs to be corrected.

**Acceptance criteria**

1. The report shows the checked period at the top.
2. The differences are displayed in a table with the columns: Date, Room, Surname, Persons Charged, Correct Persons, Amount Charged, Correct Amount, Difference.
3. Rows are sorted by date, then by room number.
4. All monetary amounts show exactly 2 decimal places in CHF, differences with a sign (`+4.20`, `-4.20`).
5. Only rooms and nights with a difference are shown in the table.
6. A second section "Needs manual check" lists every ambiguous room, every not matched guest and every unclear record, with the reason (from User Stories 2, 4 and 6).
7. The statistics from User Story 7 are shown below.

**Example:** Given the [example files](#-input-files) and the check date 08.10.2026, when the report is displayed, then the user sees a table with 1 row (Brunner), a "Needs manual check" section with 4 rows (Müller room 214, Müller room 305, Weber, Rossi), and the statistics.

**Edge case:** Given no differences and no unclear records are found, then the app displays `No differences found` and `Nothing to check manually` instead of empty tables.

#### User Story 9: Save the report to a file

As a hotel receptionist, I want to save the report as a file, so that I can archive it for documentation and review it later if needed.

**Acceptance criteria**

1. After viewing the report, the user is asked `Do you want to save the report? (yes/no)`. Only `yes`/`y` or `no`/`n` (any upper/lower case) are accepted, any other answer repeats the question.
2. If yes, the app saves the table of differences as a `.csv` file in the `reports` folder. The folder is created if it does not exist.
3. The file name is `city_tax_report_<check date>_<YYYYMMDD_HHMMSS>.csv` (for a period: `city_tax_report_<start>_<end>_<YYYYMMDD_HHMMSS>.csv`), with dates written as `YYYYMMDD`.
4. An existing file is **never overwritten**. If the file name already exists, the app adds `_2`, `_3`, … before `.csv` until it finds a free name. The file is opened in "create only" mode, so even a file created at the same moment cannot be overwritten.
5. The CSV uses the same format as the input files (UTF-8, `;` as separator, dates `DD.MM.YYYY`, amounts with 2 decimals), a header row with the columns of the table of differences (User Story 8), and one row per room and night with a difference. It can be opened directly in Excel.
6. After saving, a confirmation message shows the full path of the saved file.
7. If saving fails (folder cannot be created, no write permission, disk full, invalid path), the app displays `Report could not be saved: <reason>`, deletes any partly written file, and asks whether to try again or return to the menu without saving.
8. A failed save never stops the program or loses the report on screen.

**Example:** Given the report for 08.10.2026 has been displayed at 14:30:22 on 08.10.2026, when the user answers `yes`, then the file `reports/city_tax_report_20261008_20261008_143022.csv` is created and the user sees `Report saved to reports/city_tax_report_20261008_20261008_143022.csv`.

**Edge case 1:** Given `reports/city_tax_report_20261008_20261008_143022.csv` already exists, when the user saves within the same second, then the app saves `reports/city_tax_report_20261008_20261008_143022_2.csv` and the existing file is unchanged.

**Edge case 2:** Given the `reports` folder is read-only, when the user saves, then the app displays `Report could not be saved: permission denied` and offers `1) Try again  2) Back to menu`.

#### 🧪 Test cases (output)

Automated in `tests/test_output.py` (`test_case_1_...` to `test_case_9_...`). Run from the project folder:

```bash
.venv/bin/python -m pytest tests/test_output.py
```

| # | Type | Given | When | Then | Result |
|---|---|---|---|---|---|
| 1 | Representative | Example results of 08.10.2026 (Brunner difference, Müller ambiguous, Weber not matched, Rossi date of birth missing) | statistics are shown | `Rooms checked: 3, correct: 2, with difference: 1, ambiguous: 2, guests not matched: 1`, `Charged: 21.00, Correct: 25.20, Difference: +4.20`, `33.3 %` | passed |
| 2 | Edge | Period 28.09.2026 to 04.10.2026 | statistics are shown | one full week 28.09–04.10, `September 2026 (partial)` and `October 2026 (partial)` | passed |
| 3 | Representative | Rooms 101 (+4.20) and 9 (-4.20) with a difference | report is shown | table sorted by room (9 before 101), amounts with 2 decimals and a sign | passed |
| 4 | Representative | Same example as test 1 | report is shown | "Needs manual check" with Müller 214, Müller 305, Weber and Rossi | passed |
| 5 | Edge | No differences and no flags | report is shown | `No differences found` and `Nothing to check manually` | passed |
| 6 | Representative | Report of 08.10.2026 at 14:30:22 | file name is made | `city_tax_report_20261008_20261008_143022.csv` | passed |
| 7 | Edge | Same file name saved twice in the same second | report is saved | second file gets `_2`, first file unchanged | passed |
| 8 | Invalid | Answer `maybe` to the save question | question is asked | question is asked again | passed |
| 9 | Invalid | `reports` folder is read-only | report is saved | `Report could not be saved: permission denied`, `1) Try again  2) Back to menu`, program does not stop | passed |

Last run: 03.12.2026.
