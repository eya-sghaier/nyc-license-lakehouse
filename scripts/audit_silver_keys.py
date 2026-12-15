
import csv
from pathlib import Path
from collections import defaultdict

DATA = Path("datasets")

FILES = [
    "ptev-4hud_version_999.csv",
    "ptev-4hud_version_1000.csv",
    "ptev-4hud_version_1001.csv",
    "ptev-4hud_version_1002.csv",
]


def load_snapshot(filename):
    records = {}

    with (DATA / filename).open(
        encoding="utf-8-sig", newline=""
    ) as file:
        for row in csv.DictReader(file):
            key = (
                row["application_id"].strip(),
                row["business_unique_id"].strip(),
            )

            if not all(key):
                raise ValueError(f"Missing key in {filename}: {key}")

            if key in records:
                raise ValueError(f"Duplicate composite key in {filename}: {key}")

            records[key] = row

    return records


snapshots = [(name, load_snapshot(name)) for name in FILES]

for (previous_name, previous), (current_name, current) in zip(
    snapshots, snapshots[1:]
):
    previous_keys = set(previous)
    current_keys = set(current)

    added = current_keys - previous_keys
    removed = previous_keys - current_keys
    shared = previous_keys & current_keys

    changed = defaultdict(int)

    for key in shared:
        for column in current[key]:
            if previous[key][column] != current[key][column]:
                changed[column] += 1

    changed_records = sum(
        1 for key in shared
        if previous[key] != current[key]
    )

    print(f"\n{'=' * 65}")
    print(f"{previous_name} -> {current_name}")
    print(f"Previous keys: {len(previous_keys):,}")
    print(f"Current keys:  {len(current_keys):,}")
    print(f"New keys:      {len(added):,}")
    print(f"Removed keys:  {len(removed):,}")
    print(f"Shared keys:   {len(shared):,}")
    print(f"Changed records among shared keys: {changed_records:,}")

    print("Changed columns:")
    if changed:
        for column, count in sorted(changed.items()):
            print(f"  {column}: {count:,} records")
    else:
        print("  None")
