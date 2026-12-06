import csv
from pathlib import Path
from collections import defaultdict

FOLDER = Path(__file__).parent
FILES = [
    "ptev-4hud_version_1002.csv",
]

for filename in FILES:
    groups = defaultdict(list)

    with (FOLDER / filename).open(
        encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            groups[row["application_id"].strip()].append(row)

    print(f"\n{filename}")

    for rows in groups.values():
        if len(rows) < 2:
            continue

        differing = [
            col for col in rows[0]
            if len({r.get(col, "") for r in rows}) > 1
        ]

        print("\nDuplicate group:")
        print("Different columns:", differing)

        for col in ["application_id", "license_number"]:
            populated = sum(bool(r.get(col, "").strip()) for r in rows)
            print(f"{col}: {populated}/{len(rows)} populated")