from datetime import datetime, timezone

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

from lakehouse.storage import get_s3_uri, get_storage_options


def file_count(table):
    return len(table.file_uris())


def main():
    options = get_storage_options()

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    table_uri = get_s3_uri(f"demo/optimization/{run_id}")

    print("=" * 60)
    print("COMPACTION AND Z-ORDER DEMONSTRATION")
    print("=" * 60)
    print(f"Run ID: {run_id}")

    # 1. Create 20 small files using separate writes.
    for i in range(20):
        data = pa.table({
            "record_id": pa.array([f"R{i:03d}"], type=pa.string()),
            "category": pa.array(
                [f"Category_{i % 4}"],
                type=pa.string()
            ),
            "amount": pa.array([float(i * 10)], type=pa.float64()),
        })

        write_deltalake(
            table_uri,
            data,
            mode="overwrite" if i == 0 else "append",
            storage_options=options,
        )

    table = DeltaTable(table_uri, storage_options=options)
    initial_files = file_count(table)
    initial_rows = table.to_pyarrow_table().num_rows
    initial_version = table.version()

    print("\nInitial table:")
    print(f"  Version: {initial_version}")
    print(f"  Rows: {initial_rows}")
    print(f"  Data files: {initial_files}")

    assert initial_rows == 20
    assert initial_files >= 10, "Expected multiple small files."

    # 2. Compact small files.
    print("\nRunning COMPACTION...")

    compact_result = table.optimize.compact(
        target_size=1024 * 1024
    )

    table = DeltaTable(table_uri, storage_options=options)
    compacted_files = file_count(table)
    compacted_rows = table.to_pyarrow_table().num_rows

    print(f"  Metrics: {compact_result}")
    print(f"  Files before: {initial_files}")
    print(f"  Files after: {compacted_files}")
    print(f"  Rows after: {compacted_rows}")

    assert compacted_files < initial_files
    assert compacted_rows == initial_rows

    # 3. Add more small files to make Z-order measurable.
    for i in range(20, 30):
        data = pa.table({
            "record_id": pa.array([f"R{i:03d}"], type=pa.string()),
            "category": pa.array(
                [f"Category_{i % 4}"],
                type=pa.string()
            ),
            "amount": pa.array([float(i * 10)], type=pa.float64()),
        })

        write_deltalake(
            table_uri,
            data,
            mode="append",
            storage_options=options,
        )

    table = DeltaTable(table_uri, storage_options=options)
    before_zorder_files = file_count(table)
    before_zorder_rows = table.to_pyarrow_table().num_rows

    print("\nBefore Z-order:")
    print(f"  Rows: {before_zorder_rows}")
    print(f"  Data files: {before_zorder_files}")

    # 4. Apply Z-order on category and record_id.
    print("\nRunning Z-ORDER...")

    zorder_result = table.optimize.z_order(
        columns=["category", "record_id"],
        target_size=1024 * 1024,
    )

    table = DeltaTable(table_uri, storage_options=options)
    final_data = table.to_pyarrow_table()
    final_files = file_count(table)
    final_rows = final_data.num_rows

    print(f"  Metrics: {zorder_result}")
    print(f"  Files before: {before_zorder_files}")
    print(f"  Files after: {final_files}")
    print(f"  Rows after: {final_rows}")

    # 5. Verify data integrity.
    record_ids = final_data.column("record_id").to_pylist()

    assert final_rows == 30
    assert len(set(record_ids)) == 30
    assert set(record_ids) == {f"R{i:03d}" for i in range(30)}
    assert final_files < before_zorder_files

    print("\n" + "=" * 60)
    print("OPTIMIZATION DEMONSTRATION PASSED")
    print(f"Initial files: {initial_files}")
    print(f"After compaction: {compacted_files}")
    print(f"Before Z-order: {before_zorder_files}")
    print(f"After Z-order: {final_files}")
    print("All 30 records preserved.")
    print("=" * 60)


if __name__ == "__main__":
    main()