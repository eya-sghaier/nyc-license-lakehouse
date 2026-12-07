from pathlib import Path

from deltalake import DeltaTable, write_deltalake

from lakehouse.ingestion.csv_reader import read_source_batch
from lakehouse.storage import get_s3_uri, get_storage_options


BRONZE_TABLE_PATH = "bronze/license_applications"


def write_bronze_batch(
    source_path: str | Path,
    batch_id: str,
    ingested_at=None,
) -> dict:
    """
    Ingest one source batch into the Bronze Delta table.

    Existing batch IDs are rejected to prevent accidental re-ingestion.
    """

    if not batch_id or not batch_id.strip():
        raise ValueError("batch_id cannot be empty.")

    storage_options = get_storage_options()
    table_uri = get_s3_uri(BRONZE_TABLE_PATH)

    table_exists = DeltaTable.is_deltatable(
        table_uri,
        storage_options=storage_options,
    )

    if table_exists:
        delta_table = DeltaTable(
            table_uri,
            storage_options=storage_options,
        )

        existing_batches = set(
            delta_table
            .to_pyarrow_table(columns=["_batch_id"])
            .column("_batch_id")
            .to_pylist()
        )

        if batch_id in existing_batches:
            raise ValueError(
                f"Batch '{batch_id}' already exists in Bronze. "
                "Re-ingestion was refused."
            )

        write_mode = "append"
    else:
        write_mode = "error"

    arrow_table = read_source_batch(
        path=source_path,
        batch_id=batch_id,
        ingested_at=ingested_at,
    )

    rows_written = arrow_table.num_rows

    write_deltalake(
        table_uri,
        arrow_table,
        partition_by=["_batch_id"],
        mode=write_mode,
        schema_mode="merge" if table_exists else None,
        storage_options=storage_options,
    )

    result_table = DeltaTable(
        table_uri,
        storage_options=storage_options,
    )

    return {
        "table_uri": table_uri,
        "batch_id": batch_id,
        "rows_written": rows_written,
        "table_version": result_table.version(),
        "write_mode": write_mode,
    }