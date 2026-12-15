
import csv
from collections import Counter
from datetime import date
from pathlib import Path

DATA = Path("datasets")

FILES = [
    "ptev-4hud_version_999.csv",
    "ptev-4hud_version_1000.csv",
    "ptev-4hud_version_1001.csv",
    "ptev-4hud_version_1002.csv",
]

CATEGORICAL_COLUMNS = [
    "status",
    "license_type",
    "application_type",
    "intake_channel",
    "borough",
    "address_type",
    "business_category",
]

DATE_COLUMNS = [
    "submission_date",
    "date_closed",
    "temp_op_letter_issued",
    "temp_op_letter_expiration",
]


def parse_date(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return "INVALID"


def parse_float(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return "INVALID"


for filename in FILES:
    with (DATA / filename).open(
        encoding="utf-8-sig", newline=""
    ) as file:
        rows = list(csv.DictReader(file))

    print("\n" + "=" * 70)
    print(filename)
    print(f"Rows: {len(rows):,}")

    # Missing values
    print("\nMissing values:")
    for column in [
        "application_id",
        "business_unique_id",
        "license_number",
        "submission_date",
        "status",
        "business_category",
        "latitude",
        "longitude",
    ]:
        missing = sum(
            not (row.get(column) or "").strip()
            for row in rows
        )
        print(f"  {column}: {missing:,}")

    # Categorical domains
    print("\nCategorical values:")
    for column in CATEGORICAL_COLUMNS:
        counts = Counter(
            (row.get(column) or "").strip() or "<EMPTY>"
            for row in rows
        )
        print(f"\n  {column}: {len(counts)} distinct values")
        for value, count in counts.most_common(15):
            print(f"    {value}: {count:,}")

    # Date validation
    print("\nDate validation:")
    parsed = {
        column: [parse_date(row.get(column)) for row in rows]
        for column in DATE_COLUMNS
    }

    for column, values in parsed.items():
        print(
            f"  {column}: "
            f"invalid={sum(v == 'INVALID' for v in values):,}, "
            f"missing={sum(v is None for v in values):,}"
        )

    negative_processing = sum(
        submission not in (None, "INVALID")
        and closed not in (None, "INVALID")
        and closed < submission
        for submission, closed in zip(
            parsed["submission_date"],
            parsed["date_closed"],
        )
    )
    print(f"  date_closed before submission_date: {negative_processing:,}")

    # Coordinate validation
    coordinates = [
        (
            parse_float(row.get("latitude")),
            parse_float(row.get("longitude")),
        )
        for row in rows
    ]

    incomplete = sum(
        (lat is None) != (lon is None)
        for lat, lon in coordinates
    )
    invalid = sum(
        lat == "INVALID" or lon == "INVALID"
        for lat, lon in coordinates
    )
    zero_pairs = sum(
        lat == 0 and lon == 0
        for lat, lon in coordinates
    )
    out_of_range = sum(
        isinstance(lat, float)
        and isinstance(lon, float)
        and not (-90 <= lat <= 90 and -180 <= lon <= 180)
        for lat, lon in coordinates
    )
    outside_project_bbox = sum(
        isinstance(lat, float)
        and isinstance(lon, float)
        and not (40 <= lat <= 41.5 and -75 <= lon <= -72.5)
        for lat, lon in coordinates
    )

    print("\nCoordinate validation:")
    print(f"  Incomplete coordinate pairs: {incomplete:,}")
    print(f"  Invalid coordinate values: {invalid:,}")
    print(f"  (0, 0) pairs: {zero_pairs:,}")
    print(f"  Globally out-of-range pairs: {out_of_range:,}")
    print(f"  Outside project bounding box: {outside_project_bbox:,}")
