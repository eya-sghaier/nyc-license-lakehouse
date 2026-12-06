from pathlib import Path
import csv
import hashlib

ROOT = Path(__file__).resolve().parents[1]

source_files = set(ROOT.glob("*.csv"))
source_files.update((ROOT / "datasets").glob("*.csv"))
source_files.update(ROOT.glob("*.xlsx"))
source_files.update((ROOT / "datasets").glob("*.xlsx"))

for path in sorted(source_files):
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    row_count = "N/A"

    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            row_count = max(0, sum(1 for _ in csv.reader(file)) - 1)

    print(
        f"{path.relative_to(ROOT)} | "
        f"bytes={path.stat().st_size} | "
        f"data_rows={row_count} | "
        f"sha256={digest.hexdigest()}"
    )
