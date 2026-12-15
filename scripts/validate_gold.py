
from deltalake import DeltaTable
import duckdb

from lakehouse.storage import get_s3_uri, get_storage_options


TABLES = {
    "monthly": "gold/applications_monthly",
    "category": "gold/applications_by_category",
    "borough": "gold/applications_by_borough",
    "processing_time": "gold/processing_time",
}

KEYS = {
    "monthly": """
        submission_year, submission_month_key,
        application_type, is_renewal, status
    """,
    "category": """
        submission_year, business_category, license_type,
        application_type, is_renewal, status
    """,
    "borough": """
        submission_year, borough, license_type,
        application_type, is_renewal, status
    """,
    "processing_time": """
        submission_year, business_category, borough,
        license_type, application_type, is_renewal
    """,
}


def main():
    options = get_storage_options()
    connection = duckdb.connect()

    # Load and register all Delta tables.
    for name, path in TABLES.items():
        table = DeltaTable(
            get_s3_uri(path),
            storage_options=options,
        )
        arrow_table = table.to_pyarrow_table()
        connection.register(name, arrow_table)

        print(
            f"{name}: {arrow_table.num_rows} rows | "
            f"columns: {len(arrow_table.schema.names)}"
        )

    print("\n=== 1. APPLICATION COUNT RECONCILIATION ===")

    silver = DeltaTable(
        get_s3_uri("silver/license_applications"),
        storage_options=options,
    )
    connection.register("silver", silver.to_pyarrow_table())

    expected = connection.execute("""
        SELECT submission_year, COUNT(*)
        FROM silver
        GROUP BY submission_year
        ORDER BY submission_year
    """).fetchall()

    valid_processing = connection.execute("""
        SELECT COUNT(*)
        FROM silver
        WHERE processing_days IS NOT NULL
          AND NOT COALESCE(has_date_order_issue, FALSE)
    """).fetchone()[0]

    all_valid = True

    for year, silver_count in expected:
        print(f"\nYear {year} | Silver: {silver_count}")

        for name in ("monthly", "category", "borough"):
            gold_count = connection.execute(f"""
                SELECT COALESCE(SUM(application_count), 0)
                FROM {name}
                WHERE submission_year = ?
            """, [year]).fetchone()[0]

            ok = gold_count == silver_count
            all_valid = all_valid and ok

            print(
                f"  {name}: {gold_count} "
                f"{'OK' if ok else 'MISMATCH'}"
            )

    processing_count = connection.execute("""
        SELECT COALESCE(SUM(completed_applications), 0)
        FROM processing_time
    """).fetchone()[0]

    processing_ok = processing_count == valid_processing
    all_valid = all_valid and processing_ok

    print(
        f"\nProcessing-time records: {processing_count} "
        f"| Silver valid records: {valid_processing} "
        f"| {'OK' if processing_ok else 'MISMATCH'}"
    )

    print("\n=== 2. DUPLICATE AGGREGATE KEYS ===")

    for name, keys in KEYS.items():
        duplicates = connection.execute(f"""
            SELECT COUNT(*)
            FROM (
                SELECT {keys}
                FROM {name}
                GROUP BY {keys}
                HAVING COUNT(*) > 1
            ) duplicates
        """).fetchone()[0]

        ok = duplicates == 0
        all_valid = all_valid and ok

        print(
            f"{name}: {duplicates} duplicate groups "
            f"{'OK' if ok else 'FAIL'}"
        )

    print("\n=== 3. PROCESSING-TIME SANITY ===")

    invalid = connection.execute("""
        SELECT COUNT(*)
        FROM processing_time
        WHERE avg_processing_days < 0
           OR median_processing_days < 0
           OR min_processing_days < 0
           OR max_processing_days < 0
           OR completed_applications <= 0
    """).fetchone()[0]

    ok = invalid == 0
    all_valid = all_valid and ok
    print(f"Invalid processing aggregates: {invalid} {'OK' if ok else 'FAIL'}")

    print("\n=== FINAL RESULT ===")
    print("GOLD VALIDATION PASSED" if all_valid else "GOLD VALIDATION FAILED")

    connection.close()


if __name__ == "__main__":
    main()
