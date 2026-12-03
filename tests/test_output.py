# Tests for US-7 to US-9: statistics, report and saving
# The test cases 1 to 9 are the ones of the README (Test cases output).

import os
from datetime import date, datetime

import pytest

from config import FLAG_INVALID_DATE, FLAG_MISSING_VALUE
from output import save_report as save_report_module
from output.check_statistics import (calculate_statistics, format_difference, group_flags,
                                     totals_per_month, totals_per_week)
from output.save_report import make_file_name, save_report, write_report_file
from output.show_report import collect_differences, collect_manual_check, show_report
from start_screen import ask_yes_no

EXAMPLE_NIGHT = date(2026, 10, 8)  # night of the example results (conftest.py)
NOW = datetime(2026, 10, 8, 14, 30, 22)


# --- US-7: statistics ---

def test_case_1_statistics_of_the_example(example_results, example_flags):
    statistics = calculate_statistics(example_results, example_flags)

    assert statistics["checked"] == 3
    assert statistics["ok"] == 2
    assert statistics["with_difference"] == 1
    assert statistics["ambiguous"] == 2
    assert statistics["not_matched"] == 1
    assert statistics["charged"] == 21.00
    assert statistics["correct"] == 25.20
    assert statistics["difference"] == 4.20
    assert statistics["difference_share"] == 33.3


def test_case_2_full_week_and_partial_months(example_results):
    results_per_night = {}
    for day in range(28, 31):
        results_per_night[date(2026, 9, day)] = example_results
    for day in range(1, 5):
        results_per_night[date(2026, 10, day)] = example_results

    weeks = totals_per_week(results_per_night)
    months = totals_per_month(results_per_night)

    assert [label for label, _ in weeks] == ["28.09.2026 - 04.10.2026"]
    assert [label for label, _ in months] == ["September 2026 (partial)", "October 2026 (partial)"]


def test_no_compared_room_gives_zero_percent():
    assert calculate_statistics([], [])["difference_share"] == 0


def test_flags_are_grouped_by_kind(example_flags):
    flags = example_flags + [
        {"file": "BSCT", "line": 3, "surname": "X", "kind": FLAG_INVALID_DATE, "reason": "..."},
        {"file": "Morphe", "line": 4, "surname": "Y", "kind": FLAG_MISSING_VALUE, "reason": "..."},
    ]

    assert group_flags(flags) == {FLAG_MISSING_VALUE: 2, FLAG_INVALID_DATE: 1}


@pytest.mark.parametrize("amount, text", [(4.2, "+4.20"), (-4.2, "-4.20"), (0, "0.00"), (-0.0, "0.00")])
def test_format_difference(amount, text):
    assert format_difference(amount) == text


# --- US-8: report ---

def test_case_3_differences_are_sorted_by_room_as_numbers(example_results):
    example_results.append({"room": "9", "surname": "FREI", "charged_persons": 2,
                            "correct_persons": 1, "charged_amount": 8.40, "correct_amount": 4.20,
                            "difference": -4.20, "status": "difference"})

    differences = collect_differences({EXAMPLE_NIGHT: example_results})

    assert [row["room"] for row in differences] == ["9", "101"]


def test_case_4_needs_manual_check(example_results, example_flags):
    manual_check = collect_manual_check({EXAMPLE_NIGHT: example_results}, example_flags)

    assert [(entry["room"], entry["surname"]) for entry in manual_check] == [
        ("214", "MUELLER"), ("305", "MUELLER"), ("-", "Weber"), ("-", "Rossi")]
    assert manual_check[0]["reason"] == "ambiguous: surname in rooms 214, 305"
    assert manual_check[3]["reason"] == "BSCT line 11: departure missing"


def test_case_5_nothing_found(example_results, capsys):
    ok_rooms = [result for result in example_results if result["status"] == "ok"]

    differences = show_report({EXAMPLE_NIGHT: ok_rooms}, [])

    assert differences == []
    output = capsys.readouterr().out
    assert "No differences found" in output
    assert "Nothing to check manually" in output


# --- US-9: save the report ---

def test_case_6_file_name():
    assert make_file_name(EXAMPLE_NIGHT, None, NOW) == "city_tax_report_20261008_20261008_143022.csv"
    assert (make_file_name(date(2026, 10, 1), date(2026, 10, 7), NOW)
            == "city_tax_report_20261001_20261007_20261008_143022.csv")


def test_case_7_existing_file_is_never_overwritten(tmp_path, example_results):
    differences = collect_differences({EXAMPLE_NIGHT: example_results})
    file_name = make_file_name(EXAMPLE_NIGHT, None, NOW)

    first = write_report_file(differences, tmp_path, file_name)
    first_content = first.read_text(encoding="utf-8")
    second = write_report_file(differences, tmp_path, file_name)

    assert second.name == "city_tax_report_20261008_20261008_143022_2.csv"
    assert first.read_text(encoding="utf-8") == first_content


def test_saved_csv_uses_the_input_format(tmp_path, example_results):
    differences = collect_differences({EXAMPLE_NIGHT: example_results})

    path = write_report_file(differences, tmp_path, "report.csv")

    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == ("Date;Room;Surname;Persons Charged;Correct Persons;"
                        "Amount Charged;Correct Amount;Difference")
    assert lines[1] == "08.10.2026;101;BRUNNER;2;3;8.40;12.60;+4.20"


def test_case_8_other_answers_ask_again(type_answers, capsys):
    type_answers("maybe", "", "Y")

    assert ask_yes_no("Do you want to save the report? (yes/no): ") is True
    assert capsys.readouterr().out.count("Please answer yes or no") == 2


@pytest.mark.skipif(os.name != "posix" or os.geteuid() == 0,
                    reason="needs file permissions of a normal user")
def test_case_9_read_only_folder(tmp_path, monkeypatch, type_answers, capsys, example_results):
    reports = tmp_path / "reports"
    reports.mkdir()
    reports.chmod(0o555)  # read-only
    monkeypatch.setattr(save_report_module, "REPORTS_FOLDER", str(reports))
    differences = collect_differences({EXAMPLE_NIGHT: example_results})
    # yes, then 1) Try again, then 2) Back to menu
    type_answers("yes", "1", "2")

    try:
        path = save_report(differences, EXAMPLE_NIGHT)
    finally:
        reports.chmod(0o755)  # so pytest can delete the folder

    assert path is None
    output = capsys.readouterr().out
    assert output.count("Report could not be saved: permission denied") == 2
    assert list(reports.iterdir()) == []
