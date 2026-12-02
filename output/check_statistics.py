# US-7: Show statistics about the check


def count_statuses(results):
    """Count how many rooms have each status (ok, difference, ambiguous, ...)."""
    counts = {
        "ok": 0,
        "difference": 0,
        "ambiguous": 0,
        "not registered": 0,
        "no city tax": 0,
        "invalid data": 0,
    }

    for result in results:
        counts[result["status"]] += 1

    return counts


def calculate_statistics(results, flags):
    """Return the numbers of the check as a dictionary."""
    counts = count_statuses(results)

    # Only rooms with status ok or difference could really be compared
    checked = counts["ok"] + counts["difference"]

    return {
        "checked": checked,
        "correct": counts["ok"],
        "with_difference": counts["difference"],
        "ambiguous": counts["ambiguous"],
        "not_matched": counts["not registered"] + counts["no city tax"],
        "invalid_data": counts["invalid data"],
        "unclear": len(flags),
    }


if __name__ == "__main__":
    results = [
        {"room": "101", "surname": "BRUNNER", "status": "difference"},
        {"room": "220", "surname": "SCHMID", "status": "ok"},
        {"room": "118", "surname": "ROSSI", "status": "ok"},
        {"room": "214", "surname": "MUELLER", "status": "ambiguous"},
        {"room": "305", "surname": "MUELLER", "status": "ambiguous"},
        {"room": "-", "surname": "Weber", "status": "no city tax"},
    ]
    flags = [
        {"file": "BSCT", "line": 11, "surname": "Rossi", "reason": "date of birth missing"},
    ]
    print(calculate_statistics(results, flags))
