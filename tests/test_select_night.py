# Tests for US-3: Select the night to check

from datetime import date

from input_data.select_night import ask_check_night, count_guests_per_night, keep_guests_staying

BRUNNER = {"surname": "BRUNNER", "arrival": date(2026, 9, 26), "departure": date(2026, 9, 28)}
ZANETTI = {"surname": "ZANETTI", "arrival": date(2026, 9, 24), "departure": date(2026, 9, 26)}
ROSSI = {"surname": "ROSSI", "arrival": date(2026, 9, 26), "departure": date(2026, 9, 27)}


def test_count_guests_per_night():
    counts = count_guests_per_night([BRUNNER, ZANETTI, ROSSI])

    assert counts == {
        date(2026, 9, 24): 1,
        date(2026, 9, 25): 1,
        date(2026, 9, 26): 2,
        date(2026, 9, 27): 1,
    }


def test_guest_leaving_on_the_night_is_not_staying():
    """arrival <= night < departure: Zanetti leaves on 26.09, so is not counted."""
    staying = keep_guests_staying([BRUNNER, ZANETTI, ROSSI], date(2026, 9, 26))

    assert staying == [BRUNNER, ROSSI]


def test_enter_picks_the_suggested_night(type_answers):
    """The suggestion is the night with the most guests."""
    type_answers("")

    assert ask_check_night([BRUNNER, ZANETTI, ROSSI]) == date(2026, 9, 26)


def test_number_picks_a_listed_night(type_answers):
    type_answers("1")

    assert ask_check_night([BRUNNER, ZANETTI, ROSSI]) == date(2026, 9, 24)


def test_invalid_date_is_asked_again(type_answers, capsys):
    """Edge case US-3: 31.09.2026 -> "31.09.2026 is not a valid date", then asked again."""
    type_answers("31.09.2026", "abc", "27.09.2026")

    assert ask_check_night([BRUNNER]) == date(2026, 9, 27)
    output = capsys.readouterr().out
    assert "31.09.2026 is not a valid date" in output
    assert "abc is not a valid date" in output


def test_without_guests_a_date_must_be_typed(type_answers):
    type_answers("", "08.10.2026")

    assert ask_check_night([]) == date(2026, 10, 8)
