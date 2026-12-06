
import csv
from pathlib import Path
from collections import Counter

BASE = Path(__file__).parent

ARCHIVE = BASE / "Archived_License_Applications.csv"
CURRENT = BASE / "ptev-4hud_version_1002.csv"


def load_csv(path, id_column):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        rows = {}

        for row in reader:
            app_id = row.get(id_column)
            if app_id:
                rows.setdefault(app_id, []).append(row)

    return columns, rows


archive_columns, archive_rows = load_csv(ARCHIVE, "Application ID")
current_columns, current_rows = load_csv(CURRENT, "application_id")

archive_ids = set(archive_rows)
current_ids = set(current_rows)
shared_ids = archive_ids & current_ids

print("SHARED ID ANALYSIS")
print(f"Archive unique IDs: {len(archive_ids):,}")
print(f"Current unique IDs: {len(current_ids):,}")
print(f"Shared IDs: {len(shared_ids):,}")

print("\nNORMALIZED SCHEMA COMPARISON")

def normalize(name):
    return name.strip().lower().replace(" ", "_").replace("/", "_")

archive_normalized = {normalize(c): c for c in archive_columns}
current_normalized = {normalize(c): c for c in current_columns}

print("\nFields with matching normalized names:")
for name in sorted(archive_normalized.keys() & current_normalized.keys()):
    print(f"  {archive_normalized[name]}  <->  {current_normalized[name]}")

print("\nArchive-only fields:")
for name in sorted(archive_normalized.keys() - current_normalized.keys()):
    print(f"  {archive_normalized[name]}")

print("\nCurrent-only fields:")
for name in sorted(current_normalized.keys() - archive_normalized.keys()):
    print(f"  {current_normalized[name]}")

print("\nSAMPLE OF SHARED APPLICATION IDs")
print("Showing up to 15 IDs:\n")

for app_id in sorted(shared_ids)[:15]:
    old = archive_rows[app_id][0]
    new = current_rows[app_id][0]

    print(f"Application ID: {app_id}")
    print(
        f"  Archive: date={old.get('Start Date')}, "
        f"name={old.get('Business Name')}, "
        f"license={old.get('License Number')}, "
        f"status={old.get('Status')}"
    )
    print(
        f"  Current: date={new.get('submission_date')}, "
        f"name={new.get('business_name')}, "
        f"license={new.get('license_number')}, "
        f"status={new.get('status')}"
    )
    print()

print("DATE RANGES OF SHARED IDs")

archive_dates = [
    row.get("Start Date", "")
    for app_id in shared_ids
    for row in archive_rows[app_id]
    if row.get("Start Date")
]

current_dates = [
    row.get("submission_date", "")
    for app_id in shared_ids
    for row in current_rows[app_id]
    if row.get("submission_date")
]

print(f"Archive: {min(archive_dates)} to {max(archive_dates)}")
print(f"Current: {min(current_dates)} to {max(current_dates)}")
