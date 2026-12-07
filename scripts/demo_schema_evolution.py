"""Demonstrate Delta Lake schema evolution with a synthetic batch.

This script modifies the existing Bronze table. It is intentionally
separate from the normal source ingestion pipeline.
"""

from collections import Counter
from datetime import datetime, timezone

import pyarrow as pa
import pyarrow.compute as pc
from deltalake import DeltaTable, write_deltalake

from lakehouse.ingestion.schema import BRONZE_SCHEMA
from lakehouse.storage import get_s3_uri, get_storage_options


TABLE_PATH = "bronze/license_applications"
DEMO_BATCH_ID = "batch_schema_evolution_demo"
DEMO_SOURCE_FILE = "SIMULATED_SCHEMA_EVOLUTION.csv"

EXPECTED_REAL_BATCHES = {
    "batch_999": 65_887,
    "batch_1000": 65_886,
    "batch_1001": 65_885,
    "batch_1002": 65_877,
}

NEW_COLUMN = "demo_optional_score"


def main() -> None:
    table_uri = get_s3_uri(TABLE_PATH)
    storage_options = get_storage_options()

    # 1. Validate the original Bronze table before modifying it.
    before = DeltaTable(table_uri, storage_options=storage_options)

    if before.version() != 5:
        raise RuntimeError(
            f"Expected Bronze version 5, found {before.version()}. "
            "Refusing to modify the table."
        )

    before_schema = [
        field.name for field in before.schema().to_arrow()
    ]

    if before_schema != BRONZE_SCHEMA.names:
        raise RuntimeError(
            "Current Bronze schema differs from the canonical "
            "38-column schema. Refusing to continue."
        )

    before_batches = (
        before.to_pyarrow_table(columns=["_batch_id"])
        .column("_batch_id")
        .to_pylist()
    )
    before_counts = Counter(before_batches)

    if dict(before_counts) != EXPECTED_REAL_BATCHES:
        raise RuntimeError(
            "Original batch counts do not match expectations. "
            f"Found: {dict(before_counts)}"
        )

    if DEMO_BATCH_ID in before_counts:
        raise RuntimeError(
            "The demonstration batch already exists. "
            "Refusing duplicate insertion."
        )

    print("Pre-check passed.")
    print(f"Original rows: {sum(before_counts.values()):,}")
    print(f"Original columns: {len(before_schema)}")
    print(f"Original Delta version: {before.version()}")

    # 2. Extend the canonical schema only for this demonstration.
    demo_schema = BRONZE_SCHEMA.append(
        pa.field(NEW_COLUMN, pa.int64())
    )

    ingested_at = datetime.now(timezone.utc)

    records = [
        {
            "application_id": "SCHEMA_DEMO_001",
            "business_name": "Synthetic schema evolution record 001",
            "status": "DEMO_ONLY",
            "_source_file": DEMO_SOURCE_FILE,
            "_ingested_at": ingested_at,
            "_batch_id": DEMO_BATCH_ID,
            NEW_COLUMN: 0,
        },
        {
            "application_id": "SCHEMA_DEMO_002",
            "business_name": "Synthetic schema evolution record 002",
            "status": "DEMO_ONLY",
            "_source_file": DEMO_SOURCE_FILE,
            "_ingested_at": ingested_at,
            "_batch_id": DEMO_BATCH_ID,
            NEW_COLUMN: 1,
        },
    ]

    demo_table = pa.Table.from_pylist(
        records,
        schema=demo_schema,
    )

    # 3. Append with Delta schema evolution enabled.
    write_deltalake(
        table_uri,
        demo_table,
        mode="append",
        partition_by=["_batch_id"],
        schema_mode="merge",
        storage_options=storage_options,
    )

    # 4. Independently verify the resulting Delta table.
    after = DeltaTable(table_uri, storage_options=storage_options)

    result = after.to_pyarrow_table(
        columns=["_batch_id", NEW_COLUMN]
    )

    batch_column = result.column("_batch_id")
    score_column = result.column(NEW_COLUMN)

    after_counts = Counter(batch_column.to_pylist())

    expected_after = {
        **EXPECTED_REAL_BATCHES,
        DEMO_BATCH_ID: 2,
    }

    if dict(after_counts) != expected_after:
        raise RuntimeError(
            f"Unexpected batch counts: {dict(after_counts)}"
        )

    # All original records must have NULL in the new column.
    real_batch_mask = pc.is_in(
        batch_column,
        value_set=pa.array(list(EXPECTED_REAL_BATCHES)),
    )
    real_scores = score_column.filter(real_batch_mask)

    if real_scores.null_count != 263_535:
        raise RuntimeError(
            "Not all original records have NULL in the new column."
        )

    # The two simulated records must contain 0 and 1.
    demo_mask = pc.equal(batch_column, DEMO_BATCH_ID)
    demo_scores = score_column.filter(demo_mask).to_pylist()

    if sorted(demo_scores) != [0, 1]:
        raise RuntimeError(
            f"Unexpected demonstration values: {demo_scores}"
        )

    after_schema = [
        field.name for field in after.schema().to_arrow()
    ]

    if len(after_schema) != 39 or NEW_COLUMN not in after_schema:
        raise RuntimeError(
            "The expected 39-column schema was not found."
        )

    if after.version() != 6:
        raise RuntimeError(
            f"Expected Delta version 6, found {after.version()}."
        )

    print("\nSchema evolution verification PASSED.")
    print(f"New Delta version: {after.version()}")
    print(f"New column count: {len(after_schema)}")
    print(f"New column: {NEW_COLUMN} (int64)")
    print(f"Original records with NULL: {real_scores.null_count:,}")
    print(f"Synthetic records: {len(demo_scores)}")
    print(f"Synthetic values: {sorted(demo_scores)}")
    print(f"Total records: {sum(after_counts.values()):,}")
    print("\nBatch counts:")
    for batch_id, count in sorted(after_counts.items()):
        print(f"  {batch_id}: {count:,}")


if __name__ == "__main__":
    main()
