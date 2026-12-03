# Tests for US-1: Load the two lists

import pytest

from config import BSCT_COLUMNS, MORPHE_COLUMNS
from input_data import load_files
from input_data.load_files import ask_file_path, load_both_lists, read_csv_file


def test_read_csv_file_reads_semicolon_rows(write_csv):
    path = write_csv("BSCT.csv", "Name;Anreise;Abreise;Betrag", "BRUNNER;26.09.2026;28.09.2026;25.2")

    rows = read_csv_file(path, BSCT_COLUMNS)

    assert rows == [{"Name": "BRUNNER", "Anreise": "26.09.2026", "Abreise": "28.09.2026", "Betrag": "25.2"}]


def test_read_csv_file_ignores_the_excel_bom(tmp_path):
    """A file saved by Excel starts with a BOM, the first column must still be "Name"."""
    path = tmp_path / "BSCT.csv"
    path.write_bytes(b"\xef\xbb\xbfName;Anreise;Abreise;Betrag\nBRUNNER;26.09.2026;28.09.2026;25.2\n")

    rows = read_csv_file(path, BSCT_COLUMNS)

    assert rows[0]["Name"] == "BRUNNER"


def test_read_csv_file_fills_a_short_row_with_empty_texts(write_csv):
    path = write_csv("BSCT.csv", "Name;Anreise;Abreise;Betrag", "WEBER;26.09.2026")

    rows = read_csv_file(path, BSCT_COLUMNS)

    assert rows[0]["Abreise"] == ""
    assert rows[0]["Betrag"] == ""


def test_read_csv_file_refuses_a_wrong_separator(write_csv):
    path = write_csv("BSCT.csv", "Name,Anreise,Abreise,Betrag", "BRUNNER,26.09.2026,28.09.2026,25.2")

    with pytest.raises(ValueError, match="Wrong separator, expected ';'"):
        read_csv_file(path, BSCT_COLUMNS)


def test_read_csv_file_names_every_missing_column(write_csv):
    path = write_csv("Morphe.csv", "Room:;Name", "001;BRUNNER")

    with pytest.raises(ValueError, match="Missing columns: Nbp, CITY TAX"):
        read_csv_file(path, MORPHE_COLUMNS)


def test_ask_file_path_refuses_an_excel_file(tmp_path, monkeypatch, type_answers, capsys):
    """Edge case US-1: BSCT.xlsx -> "Only .csv files are supported", then asked again."""
    monkeypatch.setattr(load_files, "DATA_FOLDER", str(tmp_path / "empty"))
    csv_file = tmp_path / "BSCT.csv"
    csv_file.write_text("Name;Anreise\n", encoding="utf-8")
    type_answers("BSCT.xlsx", str(tmp_path / "missing.csv"), str(csv_file))

    path = ask_file_path("BSCT")

    assert path == csv_file
    output = capsys.readouterr().out
    assert "Only .csv files are supported" in output
    assert "File not found" in output


def test_ask_file_path_picks_a_listed_file_by_number(tmp_path, monkeypatch, type_answers):
    (tmp_path / "BSCT.csv").write_text("x;y\n", encoding="utf-8")
    (tmp_path / "Morphe.csv").write_text("x;y\n", encoding="utf-8")
    monkeypatch.setattr(load_files, "DATA_FOLDER", str(tmp_path))
    # 9 is not in the list, so the question is asked again
    type_answers("9", "2")

    assert ask_file_path("Morphe") == tmp_path / "Morphe.csv"


def test_load_both_lists_renames_the_columns(tmp_path, monkeypatch, write_csv, type_answers):
    monkeypatch.setattr(load_files, "DATA_FOLDER", str(tmp_path / "empty"))
    bsct = write_csv("BSCT.csv", "Name;Anreise;Abreise;Betrag;Vorname", "BRUNNER;26.09.2026;28.09.2026;25.2;Hans")
    morphe = write_csv("Morphe.csv", "Room:;Nbp;Name;CITY TAX", "001;2;BRUNNER;8.4")
    type_answers(str(bsct), str(morphe))

    guests, invoices = load_both_lists()

    # Only the columns of config.py are kept, with the names of the program
    assert guests == [{"surname": "BRUNNER", "arrival": "26.09.2026",
                       "departure": "28.09.2026", "stay_amount": "25.2"}]
    assert invoices == [{"room": "001", "persons": "2", "surname": "BRUNNER", "city_tax": "8.4"}]
