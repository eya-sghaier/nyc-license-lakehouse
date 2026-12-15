import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lakehouse.storage import get_s3_uri, get_storage_options


TABLES = [
    ("bronze", "bronze/license_applications", "Raw source batches with ingestion metadata."),
    ("silver", "silver/license_applications", "Cleaned application records with derived fields."),
    ("silver", "silver/dim_business_category", "Reference dimension for business categories."),
    ("gold", "gold/applications_monthly", "Monthly application aggregates."),
    ("gold", "gold/applications_by_category", "Application aggregates by business category."),
    ("gold", "gold/applications_by_borough", "Application aggregates by borough."),
    ("gold", "gold/processing_time", "Processing-time aggregates for valid completed applications."),
    ("governance", "governance/quality_log", "Quality-rule results recorded per batch."),
    ("governance", "governance/silver_lineage", "Bronze-to-Silver version lineage per batch."),
    ("metadata", "silver/_metadata/processed_batches", "Registry of batches already processed by Silver."),
    ("silver", "silver/quarantine", "Rows rejected by Silver quality rules."),
]

CATALOG_PATH = "governance/table_catalog"


def main():
    options = get_storage_options()
    generated_at = datetime.now(timezone.utc).isoformat()
    records = []

    for layer, path, description in TABLES:
        uri = get_s3_uri(path)

        if not DeltaTable.is_deltatable(uri, storage_options=options):
            print(f"NOT FOUND: {path}")
            continue

        delta_table = DeltaTable(uri, storage_options=options)
        arrow_table = delta_table.to_pyarrow_table()
        columns = arrow_table.schema.names

        records.append({
            "table_name": path.split("/")[-1],
            "layer": layer,
            "table_path": path,
            "table_uri": uri,
            "delta_version": delta_table.version(),
            "row_count": arrow_table.num_rows,
            "column_count": len(columns),
            "columns_json": json.dumps(columns),
            "description": description,
            "generated_at": generated_at,
        })

        print(
            f"CATALOGUED: {path} | "
            f"version={delta_table.version()} | "
            f"rows={arrow_table.num_rows} | "
            f"columns={len(columns)}"
        )

    if not records:
        raise RuntimeError("No Delta tables were found. Catalogue was not written.")

    catalog = pa.Table.from_pylist(records)
    write_deltalake(
        get_s3_uri(CATALOG_PATH),
        catalog,
        mode="overwrite",
        storage_options=options,
    )

    print(f"\nCatalogue written: {get_s3_uri(CATALOG_PATH)}")
    print(f"Tables catalogued: {len(records)}")
    print("CATALOG GENERATION PASSED")


if __name__ == "__main__":
    main()
