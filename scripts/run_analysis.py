
from pathlib import Path

import duckdb
import pyarrow.csv as arrow_csv
from deltalake import DeltaTable

from lakehouse.storage import get_s3_uri, get_storage_options


TABLES = {
    "monthly": "gold/applications_monthly",
    "category": "gold/applications_by_category",
    "borough": "gold/applications_by_borough",
    "processing_time": "gold/processing_time",
}

OUTPUT_DIR = Path("outputs/analysis")

SCENARIOS = {
    "S01_monthly_trends": """
        SELECT
            submission_year,
            submission_month,
            submission_month_key,
            SUM(application_count) AS total_applications
        FROM monthly
        GROUP BY ALL
        ORDER BY submission_month_key
    """,

    "S02_new_vs_renewals": """
        SELECT
            submission_year,
            submission_month,
            submission_month_key,
            application_type,
            is_renewal,
            SUM(application_count) AS total_applications
        FROM monthly
        GROUP BY ALL
        ORDER BY submission_month_key, is_renewal
    """,

    "S03_top_business_categories": """
        SELECT
            business_category,
            SUM(application_count) AS total_applications
        FROM category
        GROUP BY business_category
        ORDER BY total_applications DESC
        LIMIT 15
    """,

    "S04_borough_distribution": """
        SELECT
            borough,
            SUM(application_count) AS total_applications
        FROM borough
        GROUP BY borough
        ORDER BY total_applications DESC
    """,

    "S05_status_by_license_type": """
        SELECT
            COALESCE(NULLIF(TRIM(license_type), ''), 'Unspecified')
                AS license_type,
            status,
            SUM(application_count) AS total_applications
        FROM category
        GROUP BY ALL
        ORDER BY license_type, total_applications DESC
    """,

    "S06_processing_time_by_category": """
        SELECT
            business_category,
            SUM(completed_applications) AS completed_applications,
            ROUND(
                SUM(avg_processing_days * completed_applications)
                / NULLIF(SUM(completed_applications), 0),
                2
            ) AS weighted_avg_processing_days,
            MIN(min_processing_days) AS minimum_processing_days,
            MAX(max_processing_days) AS maximum_processing_days
        FROM processing_time
        GROUP BY business_category
        ORDER BY weighted_avg_processing_days DESC
    """,
}


def main():
    options = get_storage_options()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect()

    for name, path in TABLES.items():
        table = DeltaTable(
            get_s3_uri(path),
            storage_options=options,
        )
        arrow_table = table.to_pyarrow_table()
        connection.register(name, arrow_table)

    print("Gold tables registered successfully.")
    print(f"Output directory: {OUTPUT_DIR.resolve()}")

    for scenario_id, query in SCENARIOS.items():
        print(f"\n=== {scenario_id} ===")

        result = connection.execute(query).to_arrow_table()

        output_path = OUTPUT_DIR / f"{scenario_id}.csv"
        arrow_csv.write_csv(result, output_path)

        print(f"Rows: {result.num_rows}")
        print(f"Columns: {result.schema.names}")
        print(f"CSV: {output_path}")

        # Display a small preview.
        preview = result.slice(0, min(8, result.num_rows))
        for row in preview.to_pylist():
            print(row)

    connection.close()
    print("\nAll six business scenarios exported successfully.")


if __name__ == "__main__":
    main()
