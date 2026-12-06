
import csv
from pathlib import Path
from datetime import datetime
from collections import Counter

BASE = Path(__file__).parent

def load(path, id_column):
    result = {}

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            app_id = row.get(id_column)
            if app_id:
                result.setdefault(app_id, []).append(row)

    return result

def parse_date(value):
    if not value:
        return None

    for fmt in ("%m/%d/%Y", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass

    return None

archive = load(BASE / "Archived_License_Applications.csv", "Application ID")
current = load(BASE / "ptev-4hud_version_1002.csv", "application_id")

archive_ids = set(archive)
current_ids = set(current)
shared = archive_ids & current_ids

archive_dates = [
    parse_date(row.get("Start Date", ""))
    for rows in archive.values()
    for row in rows
]
current_dates = [
    parse_date(row.get("submission_date", ""))
    for rows in current.values()
    for row in rows
]

archive_dates = [d for d in archive_dates if d]
current_dates = [d for d in current_dates if d]

print("ACTUAL DATE RANGES")
print("Archive:", min(archive_dates), "to", max(archive_dates))
print("Current:", min(current_dates), "to", max(current_dates))

cutoff = datetime.strptime("07/21/2023", "%m/%d/%Y").date()
before_cutoff = 0
after_cutoff = 0

for rows in current.values():
    for row in rows:
        date = parse_date(row.get("submission_date", ""))
        if date:
            if date <= cutoff:
                before_cutoff += 1
            else:
                after_cutoff += 1

print("\nCURRENT SNAPSHOT SUBMISSION DATES")
print("On or before July 21, 2023:", before_cutoff)
print("After July 21, 2023:", after_cutoff)

status_pairs = Counter()
date_differences = 0
name_differences = 0
license_differences = 0

for app_id in shared:
    old = archive[app_id][0]
    new = current[app_id][0]

    old_status = (old.get("Status") or "").strip()
    new_status = (new.get("status") or "").strip()
    status_pairs[(old_status, new_status)] += 1

    if parse_date(old.get("Start Date")) != parse_date(new.get("submission_date")):
        date_differences += 1

    if (old.get("Business Name") or "").strip() != (new.get("business_name") or "").strip():
        name_differences += 1

    if (old.get("License Number") or "").strip() != (new.get("license_number") or "").strip():
        license_differences += 1

print("\nSHARED APPLICATION ID COMPARISON")
print("Shared IDs:", len(shared))
print("Different submission dates:", date_differences)
print("Different business names:", name_differences)
print("Different license numbers:", license_differences)

print("\nMOST COMMON ARCHIVE STATUS -> CURRENT STATUS PAIRS")
for pair, count in status_pairs.most_common(15):
    print(f"{pair[0] or '(blank)'} -> {pair[1] or '(blank)'}: {count:,}")

print("\nDUPLICATE ID GROUPS")
print("Archive:", sum(len(v) > 1 for v in archive.values()))
print("Current:", sum(len(v) > 1 for v in current.values()))
