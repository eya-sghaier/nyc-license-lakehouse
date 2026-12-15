from datetime import datetime, timezone

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

from lakehouse.storage import get_s3_uri, get_storage_options


def main():
    options = get_storage_options()

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    base_path = f"demo/rgpd_deletion/{run_id}"

    subject_id = "SUBJECT-001"
    subject_email = "synthetic.subject@example.invalid"

    layers = ["bronze", "silver", "gold"]
    table_uris = {
        layer: get_s3_uri(f"{base_path}/{layer}")
        for layer in layers
    }

    print("=" * 60)
    print("RGPD DELETION AND VACUUM DEMONSTRATION")
    print("=" * 60)
    print(f"Run ID: {run_id}")
    print("All tables contain synthetic demonstration data.")

    # 1. Create the same synthetic subject in all three layers.
    initial_data = pa.table({
        "record_id": pa.array(
            [subject_id, "SUBJECT-002"],
            type=pa.string()
        ),
        "subject_email": pa.array(
            [subject_email, "other@example.invalid"],
            type=pa.string()
        ),
        "value": pa.array([100, 200], type=pa.int64()),
    })

    pre_delete_versions = {}

    for layer in layers:
        write_deltalake(
            table_uris[layer],
            initial_data,
            mode="overwrite",
            storage_options=options,
        )

        table = DeltaTable(table_uris[layer], storage_options=options)
        pre_delete_versions[layer] = table.version()

        print(
            f"\n{layer.upper()}: initial version={table.version()}, "
            f"rows={table.to_pyarrow_table().num_rows}"
        )

    # 2. Logically delete the subject from every layer.
    deletion_time = datetime.now(timezone.utc).isoformat()
    registry_records = []

    for layer in layers:
        table = DeltaTable(table_uris[layer], storage_options=options)

        result = table.delete(
            predicate=f"record_id = '{subject_id}'"
        )

        updated_table = DeltaTable(
            table_uris[layer],
            storage_options=options
        )
        remaining = updated_table.to_pyarrow_table()

        record_ids = remaining.column("record_id").to_pylist()

        assert subject_id not in record_ids
        assert "SUBJECT-002" in record_ids
        assert remaining.num_rows == 1

        registry_records.append({
            "subject_token": subject_id,
            "layer": layer,
            "deleted_at": deletion_time,
            "pre_delete_version": pre_delete_versions[layer],
            "post_delete_version": updated_table.version(),
            "operation": "DELETE",
        })

        print(f"\n{layer.upper()} logical deletion:")
        print(f"  Delete result: {result}")
        print(f"  New version: {updated_table.version()}")
        print(f"  Remaining IDs: {record_ids}")

    # 3. Create a deletion registry without storing personal information.
    registry_uri = get_s3_uri(f"{base_path}/deletion_registry")

    registry_data = pa.Table.from_pylist(
        registry_records,
        schema=pa.schema([
            ("subject_token", pa.string()),
            ("layer", pa.string()),
            ("deleted_at", pa.string()),
            ("pre_delete_version", pa.int64()),
            ("post_delete_version", pa.int64()),
            ("operation", pa.string()),
        ])
    )

    write_deltalake(
        registry_uri,
        registry_data,
        mode="overwrite",
        storage_options=options,
    )

    print("\nDeletion registry created.")
    print(f"Registry entries: {len(registry_records)}")

    # 4. Prove that historical versions are readable BEFORE VACUUM.
    print("\nChecking historical versions before VACUUM...")

    for layer in layers:
        historical_table = DeltaTable(
            table_uris[layer],
            version=pre_delete_versions[layer],
            storage_options=options,
        )

        historical_data = historical_table.to_pyarrow_table()
        historical_ids = historical_data.column("record_id").to_pylist()

        assert subject_id in historical_ids

        print(
            f"  {layer.upper()}: historical version "
            f"{pre_delete_versions[layer]} is readable; "
            f"{historical_data.num_rows} rows."
        )

    # 5. Physically remove obsolete files using VACUUM.
    print("\nRunning VACUUM with zero-hour retention...")

    vacuum_results = {}

    for layer in layers:
        table = DeltaTable(table_uris[layer], storage_options=options)

        deleted_files = table.vacuum(
            retention_hours=0,
            dry_run=False,
            enforce_retention_duration=False,
        )

        vacuum_results[layer] = deleted_files

        print(f"\n{layer.upper()}:")
        print(f"  Physically removed files: {len(deleted_files)}")

        for file_path in deleted_files:
            print(f"    {file_path}")

    # 6. Verify current data and attempt historical reads again.
    print("\nFinal verification:")

    for layer in layers:
        current_table = DeltaTable(
            table_uris[layer],
            storage_options=options,
        )
        current_data = current_table.to_pyarrow_table()
        current_ids = current_data.column("record_id").to_pylist()

        assert subject_id not in current_ids
        assert current_ids == ["SUBJECT-002"]
        assert len(vacuum_results[layer]) > 0

        print(f"\n{layer.upper()}:")
        print(f"  Current records: {current_ids}")
        print(f"  Files removed: {len(vacuum_results[layer])}")

        try:
            historical_table = DeltaTable(
                table_uris[layer],
                version=pre_delete_versions[layer],
                storage_options=options,
            )
            historical_table.to_pyarrow_table()

            print(
                "  Historical version is still readable "
                "(inspect storage cleanup before claiming full removal)."
            )

        except Exception as error:
            print("  Historical version is no longer readable.")
            print(f"  Expected after file cleanup: {type(error).__name__}")

    print("\n" + "=" * 60)
    print("RGPD DELETION DEMONSTRATION PASSED")
    print("Logical deletion verified in Bronze, Silver and Gold.")
    print("Deletion registry created.")
    print("VACUUM executed and obsolete files removed.")
    print("=" * 60)


if __name__ == "__main__":
    main()