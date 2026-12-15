
from datetime import datetime, timezone

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

from lakehouse.storage import get_s3_uri, get_storage_options


def main():
    options = get_storage_options()

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    table_uri = get_s3_uri(f"demo/check_atomicity/{run_id}")

    print("=" * 60)
    print("CHECK CONSTRAINT AND ATOMICITY DEMONSTRATION")
    print("=" * 60)

    # 1. Create a table with valid records.
    initial_data = pa.table({
        "record_id": pa.array(["A001", "A002"], type=pa.string()),
        "amount": pa.array([100.0, 250.0], type=pa.float64()),
    })

    write_deltalake(
        table_uri,
        initial_data,
        storage_options=options,
    )

    table = DeltaTable(table_uri, storage_options=options)

    initial_version = table.version()
    initial_rows = table.to_pyarrow_table().num_rows

    print(f"\nInitial version: {initial_version}")
    print(f"Initial row count: {initial_rows}")

    # 2. Add a genuine Delta CHECK constraint.
    table.alter.add_constraint({
        "amount_non_negative": "amount >= 0",
    })

    table = DeltaTable(table_uri, storage_options=options)

    print("\nCHECK constraint added.")
    print("Configuration:", table.metadata().configuration)

    constrained_version = table.version()
    constrained_rows = table.to_pyarrow_table().num_rows

    # 3. Attempt an invalid write.
    invalid_data = pa.table({
        "record_id": pa.array(["A003"], type=pa.string()),
        "amount": pa.array([-50.0], type=pa.float64()),
    })

    rejected = False

    print("\nAttempting to write amount = -50...")

    try:
        write_deltalake(
            table_uri,
            invalid_data,
            mode="append",
            storage_options=options,
        )
    except Exception as error:
        rejected = True
        print("\nInvalid write rejected as expected.")
        print("Error type:", type(error).__name__)
        print("Error:", str(error)[:500])

    # 4. Verify atomicity.
    final_table = DeltaTable(table_uri, storage_options=options)
    final_version = final_table.version()
    final_data = final_table.to_pyarrow_table()

    final_rows = final_data.num_rows
    final_ids = final_data["record_id"].to_pylist()

    print("\nVerification:")
    print("Version before invalid write:", constrained_version)
    print("Version after invalid write: ", final_version)
    print("Rows before invalid write:   ", constrained_rows)
    print("Rows after invalid write:    ", final_rows)
    print("Record IDs:", final_ids)

    assert rejected, "The invalid write was unexpectedly accepted."
    assert final_version == constrained_version, (
        "Delta version changed after rejected write."
    )
    assert final_rows == constrained_rows, (
        "Table row count changed after rejected write."
    )
    assert "A003" not in final_ids, (
        "Invalid record was unexpectedly committed."
    )
    assert final_rows == initial_rows == 2

    print("\n" + "=" * 60)
    print("CHECK CONSTRAINT AND ATOMICITY DEMONSTRATION PASSED")
    print("The invalid write was rejected.")
    print("No partial data was committed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
