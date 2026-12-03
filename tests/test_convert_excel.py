# Tests for roadmap step 1: convert the Excel exports into CSV files

import os

import pytest

from input_data.convert_excel import convert_exports, needs_conversion
from input_data.load_files import read_csv_file


def test_no_excel_file_nothing_to_convert(tmp_path):
    assert not needs_conversion(tmp_path / "BSCT.xlsx", tmp_path / "BSCT.csv")


def test_excel_without_csv_is_converted(tmp_path):
    (tmp_path / "BSCT.xlsx").write_text("fake")

    assert needs_conversion(tmp_path / "BSCT.xlsx", tmp_path / "BSCT.csv")


def test_only_a_newer_excel_file_is_converted(tmp_path):
    excel_file = tmp_path / "BSCT.xlsx"
    csv_file = tmp_path / "BSCT.csv"
    excel_file.write_text("fake")
    csv_file.write_text("fake")

    # os.utime sets the time of the last change (in seconds)
    os.utime(excel_file, (2000, 2000))
    os.utime(csv_file, (1000, 1000))
    assert needs_conversion(excel_file, csv_file)

    os.utime(csv_file, (3000, 3000))
    assert not needs_conversion(excel_file, csv_file)


def test_morphe_export_is_converted_to_a_semicolon_csv(tmp_path):
    pd = pytest.importorskip("pandas")
    pytest.importorskip("openpyxl")
    input_folder = tmp_path / "input"
    csv_folder = tmp_path / "csv"
    input_folder.mkdir()

    # Like the real export: a title in row 0, the column names in row 1,
    # spaces after the column names and statistics below the "Total" row
    rows = pd.DataFrame({
        "Room:": ["001", "002", None, "x"],
        "Nbp": ["2", "1", None, "99"],
        "Name": ["BRUNNER, Hans", "** ROSSI", "Total", "stats"],
        "CITY TAX   ": ["8.4", "", "12.6", "1"],
    })
    rows.to_excel(input_folder / "Morphe.xlsx", startrow=1, index=False)

    convert_exports(input_folder, csv_folder)

    rows = read_csv_file(csv_folder / "Morphe.csv", ["Room:", "Nbp", "Name", "CITY TAX"])
    assert [row["Name"] for row in rows] == ["BRUNNER, Hans", "** ROSSI"]
    # The leading zero of the room number is kept
    assert rows[0]["Room:"] == "001"


def test_a_broken_excel_file_does_not_stop_the_program(tmp_path, capsys):
    input_folder = tmp_path / "input"
    input_folder.mkdir()
    (input_folder / "BSCT.xlsx").write_text("this is not an Excel file")

    convert_exports(input_folder, tmp_path / "csv")

    assert "BSCT.xlsx not converted" in capsys.readouterr().out
