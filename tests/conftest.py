# Shared helpers for the tests (pytest finds this file automatically)

import pytest

from config import (FLAG_MISSING_VALUE, STATUS_AMBIGUOUS, STATUS_DIFFERENCE,
                    STATUS_NO_CITY_TAX, STATUS_OK)


@pytest.fixture
def type_answers(monkeypatch):
    """Replace input() so a test can give the answers of the user in advance.

    Usage in a test: type_answers("1", "26.09.2026", "n")
    """
    def give_answers(*answers):
        remaining = iter(answers)
        monkeypatch.setattr("builtins.input", lambda question="": next(remaining))
    return give_answers


@pytest.fixture
def write_csv(tmp_path):
    """Write a CSV file in a temporary folder and return its path.

    Usage in a test: path = write_csv("BSCT.csv", "Name;Anreise", "BRUNNER;26.09.2026")
    """
    def write(file_name, *lines):
        path = tmp_path / file_name
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path
    return write


# Example of the README (US-7 and US-8): results of the night 08.10.2026
@pytest.fixture
def example_results():
    return [
        {"room": "101", "surname": "BRUNNER", "charged_persons": 2, "correct_persons": 3,
         "charged_amount": 8.40, "correct_amount": 12.60, "difference": 4.20,
         "status": STATUS_DIFFERENCE},
        {"room": "220", "surname": "SCHMID", "charged_persons": 2, "correct_persons": 2,
         "charged_amount": 8.40, "correct_amount": 8.40, "difference": 0.0, "status": STATUS_OK},
        {"room": "118", "surname": "ROSSI", "charged_persons": 1, "correct_persons": 1,
         "charged_amount": 4.20, "correct_amount": 4.20, "difference": 0.0, "status": STATUS_OK},
        {"room": "214", "surname": "MUELLER", "status": STATUS_AMBIGUOUS},
        {"room": "305", "surname": "MUELLER", "status": STATUS_AMBIGUOUS},
        {"room": "-", "surname": "Weber", "status": STATUS_NO_CITY_TAX},
    ]


@pytest.fixture
def example_flags():
    return [
        {"file": "BSCT", "line": 11, "surname": "Rossi", "kind": FLAG_MISSING_VALUE,
         "reason": "departure missing"},
    ]
