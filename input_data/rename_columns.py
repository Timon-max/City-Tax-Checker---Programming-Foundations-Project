# Translate the column names of the files into the names used in the program


def rename_columns(rows, new_names):
    """Return the rows with the column names from new_names."""
    renamed = []

    for row in rows:
        new_row = {}
        for old, new in new_names.items():
            new_row[new] = row[old]
        renamed.append(new_row)

    return renamed
