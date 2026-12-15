
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

from lakehouse.storage import get_s3_uri, get_storage_options


def status_counts(table):
    counts = {}
    for status in ("Submitted", "Approved"):
        counts[status] = table.filter(
            pa.compute.equal(table["status"], status)
        ).num_rows
    return counts


def main():
    options = get_storage_options()

    # Unique execution directory: previous demonstrations remain untouched.
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    demo_root = f"demo/correction_audit/{run_id}"

    bronze_uri = get_s3_uri(f"{demo_root}/bronze")
    silver_uri = get_s3_uri(f"{demo_root}/silver")
    audit_uri = get_s3_uri(f"{demo_root}/audit")

    initial_batch_id = f"{run_id}_initial"
    correction_batch_id = f"{run_id}_correction"

    print("=" * 65)
    print("S08 - CORRECTION USING MERGE AND DELTA TIME TRAVEL")
    print("=" * 65)
    print(f"Run ID: {run_id}")
    print("All tables are isolated under:", demo_root)

    # ---------------------------------------------------------
    # 1. Initial synthetic record in Bronze
    # ---------------------------------------------------------
    initial_bronze = pa.table({
        "record_id": pa.array(["DEMO-APP-001"], type=pa.string()),
        "application_id": pa.array(["DEMO-APP-001"], type=pa.string()),
        "business_unique_id": pa.array(
            ["DEMO-BUSINESS-001"], type=pa.string()
        ),
        "status": pa.array(["Submitted"], type=pa.string()),
        "source_batch_id": pa.array(
            [initial_batch_id], type=pa.string()
        ),
        "correction_reason": pa.array([None], type=pa.string()),
    })

    write_deltalake(
        bronze_uri,
        initial_bronze,
        storage_options=options,
    )

    print("\n[1/5] Initial record written to demo Bronze.")
    print("      Status: Submitted")

    # ---------------------------------------------------------
    # 2. Correction batch appended to Bronze
    # ---------------------------------------------------------
    correction_bronze = pa.table({
        "record_id": pa.array(["DEMO-APP-001"], type=pa.string()),
        "application_id": pa.array(["DEMO-APP-001"], type=pa.string()),
        "business_unique_id": pa.array(
            ["DEMO-BUSINESS-001"], type=pa.string()
        ),
        "status": pa.array(["Approved"], type=pa.string()),
        "source_batch_id": pa.array(
            [correction_batch_id], type=pa.string()
        ),
        "correction_reason": pa.array(
            ["Synthetic correction: original status was incorrect."],
            type=pa.string(),
        ),
    })

    write_deltalake(
        bronze_uri,
        correction_bronze,
        mode="append",
        storage_options=options,
    )

    bronze = DeltaTable(bronze_uri, storage_options=options)
    print("\n[2/5] Correction batch appended to demo Bronze.")
    print(f"      Bronze version: {bronze.version()}")
    print(f"      Bronze rows: {bronze.to_pyarrow_table().num_rows}")

    # ---------------------------------------------------------
    # 3. Initial Silver table
    # ---------------------------------------------------------
    initial_silver = initial_bronze.select([
        "record_id",
        "application_id",
        "business_unique_id",
        "status",
        "source_batch_id",
        "correction_reason",
    ])

    write_deltalake(
        silver_uri,
        initial_silver,
        storage_options=options,
    )

    silver_before = DeltaTable(silver_uri, storage_options=options)
    before_version = silver_before.version()
    before_table = silver_before.to_pyarrow_table()
    before_counts = status_counts(before_table)

    print("\n[3/5] Initial record loaded into demo Silver.")
    print(f"      Silver version: {before_version}")
    print(f"      Metrics before correction: {before_counts}")

    # ---------------------------------------------------------
    # 4. MERGE correction into Silver
    # ---------------------------------------------------------
    correction_silver = correction_bronze.select([
        "record_id",
        "application_id",
        "business_unique_id",
        "status",
        "source_batch_id",
        "correction_reason",
    ])

    (
        silver_before.merge(
            source=correction_silver,
            predicate="target.record_id = source.record_id",
            source_alias="source",
            target_alias="target",
        )
        .when_matched_update_all()
        .execute()
    )

    silver_after = DeltaTable(silver_uri, storage_options=options)
    after_version = silver_after.version()
    after_table = silver_after.to_pyarrow_table()
    after_counts = status_counts(after_table)

    print("\n[4/5] MERGE completed.")
    print(f"      Silver version after MERGE: {after_version}")
    print(f"      Metrics after correction: {after_counts}")

    # ---------------------------------------------------------
    # 5. Time travel and audit record
    # ---------------------------------------------------------
    historical = DeltaTable(
        silver_uri,
        version=before_version,
        storage_options=options,
    )
    historical_table = historical.to_pyarrow_table()

    audit_record = pa.Table.from_pylist([{
        "run_id": run_id,
        "record_id": "DEMO-APP-001",
        "correction_reason": (
            "Synthetic correction: original status was incorrect."
        ),
        "silver_version_before": before_version,
        "silver_version_after": after_version,
        "submitted_before": before_counts["Submitted"],
        "approved_before": before_counts["Approved"],
        "submitted_after": after_counts["Submitted"],
        "approved_after": after_counts["Approved"],
        "recorded_at": datetime.now(timezone.utc),
    }])

    write_deltalake(
        audit_uri,
        audit_record,
        storage_options=options,
    )

    print("\n[5/5] Time-travel verification:")
    print("      Historical status:", historical_table["status"].to_pylist())
    print("      Current status:   ", after_table["status"].to_pylist())

    print("\nAudit record written to:", audit_uri)

    # ---------------------------------------------------------
    # Final assertions
    # ---------------------------------------------------------
    assert before_counts == {"Submitted": 1, "Approved": 0}
    assert after_counts == {"Submitted": 0, "Approved": 1}
    assert historical_table["status"].to_pylist() == ["Submitted"]
    assert after_table["status"].to_pylist() == ["Approved"]
    assert after_version > before_version

    print("\n" + "=" * 65)
    print("S08 DEMONSTRATION PASSED")
    print("The historical version preserves Submitted.")
    print("The current version contains Approved.")
    print("The correction and audit are isolated from production.")
    print("=" * 65)


if __name__ == "__main__":
    main()
