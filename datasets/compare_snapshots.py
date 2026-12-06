import csv
from pathlib import Path
from collections import Counter

FOLDER = Path(__file__).parent

SNAPSHOTS = [
    "ptev-4hud_version_962.csv",
    "ptev-4hud_version_968.csv",
    "ptev-4hud_version_999.csv",
    "ptev-4hud_version_1000.csv",
    "ptev-4hud_version_1001.csv",
    "ptev-4hud_version_1002.csv",
]


def load_snapshot(filename):
    path = FOLDER / filename
    records = {}
    duplicates = 0
    missing_ids = 0

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = [c.strip() for c in reader.fieldnames]

        for row in reader:
            row = {
                (key.strip() if key else key):
                (value.strip() if value else "")
                for key, value in row.items()
            }

            app_id = row.get("application_id", "")

            if not app_id:
                missing_ids += 1
                continue

            if app_id in records:
                duplicates += 1

            records[app_id] = row

    return records, columns, duplicates, missing_ids


def compare(first, second):
    old, old_columns, old_duplicates, old_missing = first
    new, new_columns, new_duplicates, new_missing = second

    old_set = set(old)
    new_set = set(new)

    added = new_set - old_set
    removed = old_set - new_set
    common = old_set & new_set

    common_columns = set(old_columns) & set(new_columns)
    changed_records = 0
    changed_columns = Counter()

    for app_id in common:
        changed = [
            col for col in common_columns
            if old[app_id].get(col, "") != new[app_id].get(col, "")
        ]

        if changed:
            changed_records += 1
            changed_columns.update(changed)

    print("\n" + "=" * 60)
    print(f"{len(old):,} -> {len(new):,} records")
    print(f"COMPARISON: {old_name} -> {new_name}")
    print("=" * 60)

    print(f"Old records:             {len(old):,}")
    print(f"New records:             {len(new):,}")
    print(f"New application IDs:     {len(added):,}")
    print(f"Missing application IDs: {len(removed):,}")
    print(f"Updated existing IDs:    {changed_records:,}")

    print(f"Old duplicate IDs:       {old_duplicates:,}")
    print(f"New duplicate IDs:       {new_duplicates:,}")
    print(f"Old missing IDs:         {old_missing:,}")
    print(f"New missing IDs:         {new_missing:,}")

    added_columns = set(new_columns) - set(old_columns)
    removed_columns = set(old_columns) - set(new_columns)

    print("\nSCHEMA:")
    print(f"Old column count: {len(old_columns)}")
    print(f"New column count: {len(new_columns)}")
    print(f"Added columns: {sorted(added_columns)}")
    print(f"Removed columns: {sorted(removed_columns)}")
    print(f"Column order changed: {old_columns != new_columns}")

    print("\nMOST FREQUENTLY CHANGED COLUMNS:")
    if changed_columns:
        for column, count in changed_columns.most_common():
            print(f"  {column}: {count:,} records")
    else:
        print("  No changes found in common columns.")


loaded = {}

for filename in SNAPSHOTS:
    print(f"Loading {filename}...")
    loaded[filename] = load_snapshot(filename)

for i in range(len(SNAPSHOTS) - 1):
    old_name = SNAPSHOTS[i]
    new_name = SNAPSHOTS[i + 1]

    compare(loaded[old_name], loaded[new_name])