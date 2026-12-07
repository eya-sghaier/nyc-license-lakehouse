import csv
from datetime import datetime, timezone

import pyarrow as pa
import pytest

from lakehouse.ingestion.csv_reader import read_source_batch
from lakehouse.ingestion.schema import (
    DATE_COLUMNS,
    EXPECTED_SOURCE_COLUMNS,
    FLOAT_COLUMNS,
    SOURCE_TO_BRONZE,
)


def create_csv(path, overrides=None, extra_columns=None):
    """Create a small synthetic source CSV for testing."""
    overrides = overrides or {}
    extra_columns = extra_columns or []

    headers = list(EXPECTED_SOURCE_COLUMNS) + extra_columns
    row = {column: "" for column in headers}

    row.update({
        "application_id": "000123",
        "zip": "01234",
        "submission_date": "2026-12-04T00:00:00.000",
        "latitude": "40.7128",
        "longitude": "-74.0060",
    })

    for source_column, bronze_column in SOURCE_TO_BRONZE.items():
        if bronze_column in DATE_COLUMNS:
            row[source_column] = "2026-12-04T00:00:00.000"
        elif bronze_column in FLOAT_COLUMNS:
            row[source_column] = "40.5"

    row.update(overrides)

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerow(row)


def test_valid_batch_conversion_and_metadata(tmp_path):
    path = tmp_path / "sample.csv"
    create_csv(path)

    ingestion_time = datetime(2026, 12, 7, 10, 0, tzinfo=timezone.utc)

    table = read_source_batch(
        path,
        batch_id="test_batch",
        ingested_at=ingestion_time,
    )

    assert table.num_rows == 1
    assert table.num_columns == 38

    assert table.column("application_id")[0].as_py() == "000123"
    assert table.column("zip")[0].as_py() == "01234"

    assert table.schema.field("submission_date").type == pa.date32()
    assert table.column("submission_date")[0].as_py().isoformat() == "2026-12-04"

    assert table.schema.field("latitude").type == pa.float64()
    assert table.schema.field("_ingested_at").type == pa.timestamp("us", tz="UTC")

    assert table.column("_source_file")[0].as_py() == "sample.csv"
    assert table.column("_batch_id")[0].as_py() == "test_batch"
    assert table.column("license_number").null_count == 1


def test_missing_source_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_source_batch(tmp_path / "missing.csv", "batch_test")


def test_missing_column_raises(tmp_path):
    path = tmp_path / "missing_column.csv"
    headers = list(EXPECTED_SOURCE_COLUMNS)
    headers.remove("application_id")

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(headers)

    with pytest.raises(ValueError, match="Missing columns"):
        read_source_batch(path, "batch_test")


def test_unexpected_column_raises(tmp_path):
    path = tmp_path / "unexpected_column.csv"
    create_csv(path, extra_columns=["unexpected_field"])

    with pytest.raises(ValueError, match="Unexpected columns"):
        read_source_batch(path, "batch_test")


def test_invalid_date_raises(tmp_path):
    path = tmp_path / "invalid_date.csv"
    create_csv(path, overrides={"submission_date": "not-a-date"})

    with pytest.raises(pa.ArrowInvalid):
        read_source_batch(path, "batch_test")


def test_empty_batch_id_raises(tmp_path):
    path = tmp_path / "sample.csv"
    create_csv(path)

    with pytest.raises(ValueError, match="batch_id cannot be empty"):
        read_source_batch(path, "   ")


def test_naive_ingestion_timestamp_raises(tmp_path):
    path = tmp_path / "sample.csv"
    create_csv(path)

    naive_time = datetime(2026, 12, 7, 10, 0)

    with pytest.raises(ValueError, match="timezone-aware"):
        read_source_batch(path, "batch_test", naive_time)
