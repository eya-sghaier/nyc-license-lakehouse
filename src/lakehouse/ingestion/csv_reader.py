"""Read and convert a source CSV batch into the canonical Bronze schema."""

import csv
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv

from lakehouse.ingestion.schema import (
    BRONZE_SCHEMA,
    DATE_COLUMNS,
    EXPECTED_SOURCE_COLUMNS,
    FLOAT_COLUMNS,
    SOURCE_TO_BRONZE,
)


def read_source_batch(
    path: str | Path,
    batch_id: str,
    ingested_at: datetime | None = None,
) -> pa.Table:
    """Read one CSV batch and return a typed Arrow table.

    Source rows are preserved: no deduplication or quality filtering
    is performed here.
    """
    source_path = Path(path)

    if not source_path.is_file():
        raise FileNotFoundError(f"Source CSV not found: {source_path}")

    if not batch_id.strip():
        raise ValueError("batch_id cannot be empty")

    if ingested_at is None:
        ingested_at = datetime.now(timezone.utc)
    elif ingested_at.tzinfo is None or ingested_at.utcoffset() is None:
        raise ValueError("ingested_at must be timezone-aware")

    ingested_at = ingested_at.astimezone(timezone.utc)

    # Validate the header before configuring PyArrow's column types.
    with source_path.open("r", encoding="utf-8-sig", newline="") as file:
        header = next(csv.reader(file), [])

    if tuple(header) != EXPECTED_SOURCE_COLUMNS:
        missing = sorted(set(EXPECTED_SOURCE_COLUMNS) - set(header))
        unexpected = sorted(set(header) - set(EXPECTED_SOURCE_COLUMNS))

        raise ValueError(
            "Source CSV schema does not match the expected schema. "
            f"Missing columns: {missing}. "
            f"Unexpected columns: {unexpected}. "
            "Column order is also checked."
        )

    # Read every source column as text first. This prevents automatic
    # inference from converting identifiers into numbers.
    convert_options = pacsv.ConvertOptions(
        column_types={
            column: pa.string()
            for column in EXPECTED_SOURCE_COLUMNS
        },
        strings_can_be_null=True,
        null_values=[""],
    )

    source = pacsv.read_csv(
        source_path,
        convert_options=convert_options,
    )

    arrays = []

    for source_column, bronze_column in SOURCE_TO_BRONZE.items():
        values = source.column(source_column)

        if bronze_column in DATE_COLUMNS:
            date_strings = pc.utf8_slice_codeunits(
                values,
                start=0,
                stop=10,
            )
            parsed = pc.strptime(
                date_strings,
                format="%Y-%m-%d",
                unit="s",
            )
            values = pc.cast(parsed, pa.date32(), safe=True)

        elif bronze_column in FLOAT_COLUMNS:
            values = pc.cast(values, pa.float64(), safe=True)

        arrays.append(values)

    row_count = source.num_rows

    arrays.extend(
        [
            pa.array(
                [source_path.name] * row_count,
                type=pa.string(),
            ),
            pa.array(
                [ingested_at] * row_count,
                type=pa.timestamp("us", tz="UTC"),
            ),
            pa.array(
                [batch_id] * row_count,
                type=pa.string(),
            ),
        ]
    )

    return pa.Table.from_arrays(arrays, schema=BRONZE_SCHEMA)