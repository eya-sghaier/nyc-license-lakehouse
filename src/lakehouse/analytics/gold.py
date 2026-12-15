from __future__ import annotations

import duckdb
from deltalake import DeltaTable, write_deltalake

from lakehouse.storage import get_s3_uri, get_storage_options


SILVER_PATH = "silver/license_applications"

GOLD_TABLES = {
    "monthly": "gold/applications_monthly",
    "category": "gold/applications_by_category",
    "borough": "gold/applications_by_borough",
    "processing_time": "gold/processing_time",
}


def _aggregate_year(connection, year):
    """Create all business aggregates for one submission year."""

    queries = {
        "monthly": """
            SELECT
                submission_year,
                submission_month,
                submission_month_key,
                application_type,
                is_renewal,
                status,
                COUNT(*)::BIGINT AS application_count
            FROM silver
            WHERE submission_year = ?
            GROUP BY ALL
        """,

        "category": """
            SELECT
                submission_year,
                COALESCE(
                    NULLIF(TRIM(business_category), ''),
                    'Unspecified'
                ) AS business_category,
                license_type,
                application_type,
                is_renewal,
                status,
                COUNT(*)::BIGINT AS application_count
            FROM silver
            WHERE submission_year = ?
            GROUP BY ALL
        """,

        "borough": """
            SELECT
                submission_year,
                CASE
                    WHEN borough IS NULL OR TRIM(borough) = ''
                        THEN 'Unspecified'
                    ELSE TRIM(borough)
                END AS borough,
                license_type,
                application_type,
                is_renewal,
                status,
                COUNT(*)::BIGINT AS application_count
            FROM silver
            WHERE submission_year = ?
            GROUP BY ALL
        """,

        "processing_time": """
            SELECT
                submission_year,
                COALESCE(
                    NULLIF(TRIM(business_category), ''),
                    'Unspecified'
                ) AS business_category,
                CASE
                    WHEN borough IS NULL OR TRIM(borough) = ''
                        THEN 'Unspecified'
                    ELSE TRIM(borough)
                END AS borough,
                license_type,
                application_type,
                is_renewal,
                COUNT(*)::BIGINT AS completed_applications,
                ROUND(AVG(processing_days), 2) AS avg_processing_days,
                MEDIAN(processing_days) AS median_processing_days,
                MIN(processing_days) AS min_processing_days,
                MAX(processing_days) AS max_processing_days
            FROM silver
            WHERE submission_year = ?
              AND processing_days IS NOT NULL
              AND NOT COALESCE(has_date_order_issue, FALSE)
            GROUP BY ALL
        """,
    }

    return {
        name: connection.execute(query, [year]).to_arrow_table()
        for name, query in queries.items()
    }


def _write_year(table_path, data, year, options):
    """Create a table or overwrite only one year partition."""

    uri = get_s3_uri(table_path)

    if DeltaTable.is_deltatable(uri, options):
        write_deltalake(
            uri,
            data,
            mode="overwrite",
            predicate=f"submission_year = {year}",
            schema_mode="merge",
            storage_options=options,
        )
    else:
        write_deltalake(
            uri,
            data,
            mode="error",
            partition_by=["submission_year"],
            storage_options=options,
        )


def build_gold():
    options = get_storage_options()
    silver_uri = get_s3_uri(SILVER_PATH)

    if not DeltaTable.is_deltatable(silver_uri, options):
        raise RuntimeError("Silver Delta table does not exist.")

    silver_table = DeltaTable(
        silver_uri,
        storage_options=options,
    )

    connection = duckdb.connect()
    connection.register("silver", silver_table.to_pyarrow_table())

    try:
        years = [
            row[0]
            for row in connection.execute("""
                SELECT DISTINCT submission_year
                FROM silver
                WHERE submission_year IS NOT NULL
                ORDER BY submission_year
            """).fetchall()
        ]

        if not years:
            raise RuntimeError("No submission years found.")

        print(f"Silver version: {silver_table.version()}")
        print(f"Years to process: {years}")

        for year in years:
            aggregates = _aggregate_year(connection, year)

            print(f"\n=== Processing {year} ===")

            for name, data in aggregates.items():
                _write_year(
                    GOLD_TABLES[name],
                    data,
                    int(year),
                    options,
                )
                print(f"{name}: {data.num_rows} rows written")

        print("\n=== GOLD TABLE VALIDATION ===")

        for name, path in GOLD_TABLES.items():
            table = DeltaTable(
                get_s3_uri(path),
                storage_options=options,
            )
            print(
                f"{name}: {table.to_pyarrow_table().num_rows} rows "
                f"| version {table.version()}"
            )

    finally:
        connection.close()


if __name__ == "__main__":
    build_gold()