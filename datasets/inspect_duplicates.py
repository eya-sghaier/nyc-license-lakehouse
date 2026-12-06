import csv
from pathlib import Path
from collections import defaultdict

FOLDER = Path(__file__).parent

FILES = [
    "ptev-4hud_version_999.csv",
    "ptev-4hud_version_1000.csv",
    "ptev-4hud_version_1001.csv",
    "ptev-4hud_version_1002.csv",
]


def inspect(filename):
    groups = defaultdict(list)

    with (FOLDER / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames

        for row in reader:
            app_id = row.get("application_id", "").strip()
            if app_id:
                groups[app_id].append(row)

    duplicates = [
        rows for rows in groups.values() if len(rows) > 1
    ]

    identical_groups = 0
    conflicting_groups = 0
    differing_columns = set()

    for rows in duplicates:
        if all(row == rows[0] for row in rows[1:]):
            identical_groups += 1
        else:
            conflicting_groups += 1
            for column in columns:
                values = {row.get(column, "") for row in rows}
                if len(values) > 1:
                    differing_columns.add(column)

    print(f"\n{filename}")
    print(f"Unique application IDs: {len(groups):,}")
    print(f"Duplicate ID groups: {len(duplicates):,}")
    print(f"Extra duplicate rows: {sum(len(g) - 1 for g in duplicates):,}")
    print(f"Identical duplicate groups: {identical_groups:,}")
    print(f"Conflicting duplicate groups: {conflicting_groups:,}")
    print(f"Columns differing in duplicate groups: {sorted(differing_columns)}")


for filename in FILES:
    inspect(filename)