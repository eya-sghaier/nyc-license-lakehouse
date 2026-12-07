from pathlib import Path
from tempfile import TemporaryDirectory

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake


def test_append(use_merge: bool) -> None:
    with TemporaryDirectory() as temp_dir:
        table_path = Path(temp_dir) / "compatibility_test"

        # Initial table: 39-column equivalent (simplified to two columns).
        initial = pa.table({
            "id": [1, 2],
            "demo_optional_score": [10, 20],
        })

        write_deltalake(str(table_path), initial)

        # Incoming batch: older schema, without the optional column.
        incoming = pa.table({
            "id": [3, 4],
        })

        options = {"mode": "append"}

        if use_merge:
            options["schema_mode"] = "merge"

        try:
            write_deltalake(str(table_path), incoming, **options)

            result = DeltaTable(str(table_path)).to_pyarrow_table()

            print(f"schema_mode=merge: {use_merge}")
            print("Append: SUCCESS")
            print("Rows:", result.num_rows)
            print("Columns:", result.column_names)
            rows = sorted(result.to_pylist(), key=lambda row: row["id"])

            print("Rows sorted by ID:")
            for row in rows:
                print(row)

        except Exception as exc:
            print(f"schema_mode=merge: {use_merge}")
            print("Append: FAILED")
            print(type(exc).__name__, str(exc))


print("===== DEFAULT APPEND =====")
test_append(use_merge=False)

print("\n===== APPEND WITH SCHEMA MERGE =====")
test_append(use_merge=True)