
import csv
from pathlib import Path
from collections import Counter

BASE = Path(__file__).parent

FILES = [
    "Archived_License_Applications.csv",
    "ptev-4hud_version_999.csv",
    "ptev-4hud_version_1000.csv",
    "ptev-4hud_version_1001.csv",
    "ptev-4hud_version_1002.csv",
]

def inspect_file(filename):
    path = BASE / filename

    print(f"\n{'=' * 70}")
    print(filename)
    print("=" * 70)

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        rows = 0
        ids = set()
        duplicate_ids = Counter()
        dates = []

        for row in reader:
            rows += 1

            app_id = row.get("Application ID") or row.get("application_id")
            if app_id:
                ids.add(app_id)
                duplicate_ids[app_id] += 1

            date = (
                row.get("Submission Date")
                or row.get("Start Date")
                or row.get("submission_date")
            )
            if date:
                dates.append(date)

    print(f"Rows: {rows:,}")
    print(f"Columns ({len(columns)}):")
    for col in columns:
        print(f"  - {col}")

    print(f"Unique application IDs: {len(ids):,}")
    print(f"Duplicate ID groups: {sum(v > 1 for v in duplicate_ids.values())}")

    if dates:
        print(f"Submission/start date range: {min(dates)} to {max(dates)}")

    return set(columns), ids


results = {}

for filename in FILES:
    columns, ids = inspect_file(filename)
    results[filename] = {"columns": columns, "ids": ids}

archive = results[FILES[0]]

print("\n\n" + "=" * 70)
print("ARCHIVE VS CURRENT SNAPSHOTS")
print("=" * 70)

for filename in FILES[1:]:
    current = results[filename]

    print(f"\n{filename}")
    print("Columns only in archive:")
    print(sorted(archive["columns"] - current["columns"]))

    print("Columns only in current snapshot:")
    print(sorted(current["columns"] - archive["columns"]))

    print(f"Shared application IDs: "
          f"{len(archive['ids'] & current['ids']):,}")
