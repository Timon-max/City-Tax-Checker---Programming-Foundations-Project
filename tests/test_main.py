# Test of the whole program: menu, check with the README example, back to the menu

import main
from input_data import load_files


def test_whole_check_with_the_readme_example(tmp_path, monkeypatch, write_csv, type_answers, capsys):
    bsct = write_csv(
        "BSCT.csv",
        "Name;Anreise;Abreise;Betrag",
        "BRUNNER;26.09.2026;28.09.2026;25.2",
        "MÜLLER;25.09.2026;27.09.2026;16.8",
        "MÜLLER;26.09.2026;27.09.2026;4.2",
        "SCHMID;26.09.2026;27.09.2026;8.4",
        "WEBER;26.09.2026;27.09.2026;4.2",
        "ROSSI;26.09.2026;29.09.2026;12.6",
    )
    morphe = write_csv(
        "Morphe.csv",
        "Room:;Nbp;Name;CITY TAX",
        "001;2;BRUNNER;8.4",
        "002;2;MÜLLER;8.4",
        "003;1;MÜLLER;4.2",
        "004;1;SCHMID;4.2",
        "004;0;** SCHMID;4.2",
        "006;1;ROSSI;4.2",
    )
    # No Excel conversion and no listing of the real data folder in a test
    monkeypatch.setattr(main, "convert_exports", lambda: None)
    monkeypatch.setattr(load_files, "DATA_FOLDER", str(tmp_path / "empty"))
    # wrong choice, help, check (files, night, do not save), exit
    type_answers("4", "2", "1", str(bsct), str(morphe), "26.09.2026", "no", "3")

    main.main()

    output = capsys.readouterr().out
    assert "Please enter 1, 2 or 3" in output
    assert "You need two exports" in output
    assert "City tax check for the night of 26.09.2026" in output
    assert "001   BRUNNER  2                3                8.40            12.60           +4.20" in output
    assert "ambiguous: surname in rooms 002, 003" in output
    assert "WEBER    registered but no invoice (not matched)" in output
    assert "Charged: 21.00, Correct: 25.20, Difference: +4.20" in output
    assert output.rstrip().endswith("Goodbye")
