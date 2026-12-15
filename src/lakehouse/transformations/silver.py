"""Incremental Bronze-to-Silver transformation for NYC License Applications."""

from datetime import datetime, timezone

import duckdb
import pyarrow as pa
from deltalake import DeltaTable, write_deltalake

from lakehouse.storage import get_s3_uri, get_storage_options


BRONZE_PATH = "bronze/license_applications"
SILVER_PATH = "silver/license_applications"
QUARANTINE_PATH = "silver/quarantine"
DIMENSION_PATH = "silver/dim_business_category"
QUALITY_LOG_PATH = "governance/quality_log"
LINEAGE_LOG_PATH = "governance/silver_lineage"
PROCESSED_BATCHES_PATH = "silver/_metadata/processed_batches"

SCHEMA_DEMO_BATCH = "batch_schema_evolution_demo"

# Deliberately curated: contact_phone and demo_optional_score
# are not carried into Silver.
BUSINESS_COLUMNS = [
    "application_id",
    "business_unique_id",
    "license_number",
    "license_type",
    "submission_date",
    "business_name",
    "status",
    "date_closed",
    "longitude",
    "census_tract_2010",
    "census_block_2010",
    "latitude",
    "application_type",
    "building_number",
    "street",
    "street_2",
    "unit_type",
    "unit",
    "bbl",
    "city",
    "state",
    "zip",
    "bin",
    "community_board",
    "business_category",
    "temp_op_letter_issued",
    "street_3",
    "nta",
    "temp_op_letter_expiration",
    "council_district",
    "address_type",
    "intake_channel",
    "borough",
    "dba_trade_name",
]

TECHNICAL_COLUMNS = [
    "_source_file",
    "_ingested_at",
    "_batch_id",
]

QUARANTINE_COLUMNS = BUSINESS_COLUMNS + TECHNICAL_COLUMNS

REJECT_RULES = [
    ("Q01", "Composite business key is missing.", "rejected"),
    ("Q02", "Composite business key is duplicated within the batch.", "rejected"),
    ("Q03", "Submission date is missing.", "rejected"),
    ("Q04", "Application status is missing.", "rejected"),
    ("Q05", "Business category is missing.", "rejected"),
]

FLAG_RULES = [
    ("Q06", "Coordinates are incomplete, invalid, or equal to (0, 0).", "flagged"),
    ("Q07", "Closure date precedes submission date.", "flagged"),
]


def _table_exists(path: str, options: dict) -> bool:
    return DeltaTable.is_deltatable(
        get_s3_uri(path),
        storage_options=options,
    )


def _read_delta(path: str, options: dict) -> pa.Table:
    return DeltaTable(
        get_s3_uri(path),
        storage_options=options,
    ).to_pyarrow_table()


def _write_or_merge_silver(
    source: pa.Table,
    options: dict,
) -> dict:
    """Create Silver once, then incrementally MERGE subsequent batches."""

    uri = get_s3_uri(SILVER_PATH)

    if not _table_exists(SILVER_PATH, options):
        write_deltalake(
            uri,
            source,
            mode="error",
            partition_by=["submission_year"],
            storage_options=options,
        )
        return {
            "operation": "CREATE",
            "inserted": source.num_rows,
            "updated": 0,
        }

    target = DeltaTable(uri, storage_options=options)

    update_columns = [
        column for column in source.column_names
        if column != "_first_seen_batch_id"
    ]

    updates = {
        column: f"source.{column}"
        for column in update_columns
    }

    result = (
        target.merge(
            source=source,
            predicate=(
                "target.application_id = source.application_id "
                "AND target.business_unique_id = source.business_unique_id"
            ),
            source_alias="source",
            target_alias="target",
        )
        .when_matched_update(updates=updates)
        .when_not_matched_insert_all()
        .execute()
    )

    return {
        "operation": "MERGE",
        "inserted": result.get("num_target_rows_inserted", 0),
        "updated": result.get("num_target_rows_updated", 0),
    }


def _upsert_dimension(
    source: pa.Table,
    options: dict,
) -> None:
    if source.num_rows == 0:
        return

    uri = get_s3_uri(DIMENSION_PATH)

    if not _table_exists(DIMENSION_PATH, options):
        write_deltalake(
            uri,
            source,
            mode="error",
            storage_options=options,
        )
        return

    target = DeltaTable(uri, storage_options=options)

    (
        target.merge(
            source=source,
            predicate=(
                "target.business_category_id = "
                "source.business_category_id"
            ),
            source_alias="source",
            target_alias="target",
        )
        .when_not_matched_insert_all()
        .execute()
    )


def _replace_batch_output(
    path: str,
    source: pa.Table,
    batch_id: str,
    options: dict,
    partition_column: str = "_batch_id",
) -> None:
    """Make quarantine and quality outputs repeatable per batch."""

    uri = get_s3_uri(path)

    if _table_exists(path, options):
        target = DeltaTable(uri, storage_options=options)
        escaped_batch = batch_id.replace("'", "''")
        target.delete(
            predicate=f"{partition_column} = '{escaped_batch}'"
        )

    if source.num_rows == 0:
        return

    if _table_exists(path, options):
        write_deltalake(
            uri,
            source,
            mode="append",
            storage_options=options,
        )
    else:
        write_deltalake(
            uri,
            source,
            mode="error",
            partition_by=[partition_column],
            storage_options=options,
        )


def _get_processed_batches(options: dict) -> set[str]:
    if not _table_exists(PROCESSED_BATCHES_PATH, options):
        return set()

    table = _read_delta(PROCESSED_BATCHES_PATH, options)

    return set(table.column("batch_id").to_pylist())


def _record_processed_batch(
    batch_id: str,
    bronze_version: int,
    source_rows: int,
    accepted_rows: int,
    quarantined_rows: int,
    options: dict,
) -> None:
    uri = get_s3_uri(PROCESSED_BATCHES_PATH)

    record = pa.table({
        "batch_id": [batch_id],
        "bronze_version": [bronze_version],
        "source_rows": [source_rows],
        "accepted_rows": [accepted_rows],
        "quarantined_rows": [quarantined_rows],
        "processed_at": [
            datetime.now(timezone.utc)
        ],
    })

    if _table_exists(PROCESSED_BATCHES_PATH, options):
        write_deltalake(
            uri,
            record,
            mode="append",
            storage_options=options,
        )
    else:
        write_deltalake(
            uri,
            record,
            mode="error",
            storage_options=options,
        )

def _record_lineage(
    batch_id: str,
    source_version: int,
    target_version: int | None,
    operation: str,
    source_rows: int,
    accepted_rows: int,
    quarantined_rows: int,
    options: dict,
) -> None:
    """Record the Bronze-to-Silver lineage for one processed batch."""

    record = pa.table({
        "batch_id": [batch_id],
        "source_table": [BRONZE_PATH],
        "source_version": pa.array([source_version], type=pa.int64()),
        "target_table": [SILVER_PATH],
        "target_version": pa.array([target_version], type=pa.int64()),
        "operation": [operation],
        "source_rows": [source_rows],
        "accepted_rows": [accepted_rows],
        "quarantined_rows": [quarantined_rows],
        "recorded_at": [datetime.now(timezone.utc)],
    })

    _replace_batch_output(
        LINEAGE_LOG_PATH,
        record,
        batch_id,
        options,
        partition_column="batch_id",
    )

def _process_batch(
    connection: duckdb.DuckDBPyConnection,
    batch_id: str,
    batch: pa.Table,
    bronze_version: int,
    options: dict,
) -> dict:
    """Validate, quarantine, enrich and MERGE one Bronze batch."""

    connection.register("batch_source", batch)

    checks = """
        SELECT
            *,
            (
                application_id IS NULL
                OR trim(application_id) = ''
                OR business_unique_id IS NULL
                OR trim(business_unique_id) = ''
            ) AS _key_invalid,

            (
                count(*) OVER (
                    PARTITION BY application_id, business_unique_id
                ) > 1
            ) AS _duplicate_key,

            submission_date IS NULL AS _missing_submission_date,

            (
                status IS NULL OR trim(status) = ''
            ) AS _missing_status,

            (
                business_category IS NULL
                OR trim(business_category) = ''
            ) AS _missing_business_category,

            COALESCE(
                (
                    (latitude IS NULL) <> (longitude IS NULL)
                    OR (latitude IS NOT NULL AND
                        (latitude < -90 OR latitude > 90))
                    OR (longitude IS NOT NULL AND
                        (longitude < -180 OR longitude > 180))
                    OR (latitude = 0 AND longitude = 0)
                ),
                FALSE
            ) AS _invalid_coordinates,

            (
                date_closed IS NOT NULL
                AND submission_date IS NOT NULL
                AND date_closed < submission_date
            ) AS _date_order_issue

        FROM batch_source
    """

    connection.execute(
        f"CREATE OR REPLACE TEMP VIEW checked AS {checks}"
    )

    classified = """
        SELECT
            *,
            concat_ws(
                '; ',
                CASE WHEN _key_invalid
                    THEN 'Q01: missing composite key' END,
                CASE WHEN _duplicate_key
                    THEN 'Q02: duplicate composite key' END,
                CASE WHEN _missing_submission_date
                    THEN 'Q03: missing submission date' END,
                CASE WHEN _missing_status
                    THEN 'Q04: missing status' END,
                CASE WHEN _missing_business_category
                    THEN 'Q05: missing business category' END
            ) AS _quality_errors
        FROM checked
    """

    connection.execute(
        f"CREATE OR REPLACE TEMP VIEW classified AS {classified}"
    )

    rejected_condition = """
        _key_invalid
        OR _duplicate_key
        OR _missing_submission_date
        OR _missing_status
        OR _missing_business_category
    """

    quarantine_columns = ", ".join(
        f'"{column}"' for column in QUARANTINE_COLUMNS
    )

    quarantine = connection.execute(
        f"""
        SELECT
            {quarantine_columns},
            _quality_errors,
            current_timestamp AS _quarantined_at
        FROM classified
        WHERE {rejected_condition}
        """
    ).to_arrow_table()

    metrics = connection.execute(
        f"""
        SELECT
            count(*) AS total,
            count(*) FILTER (WHERE _key_invalid) AS q01,
            count(*) FILTER (WHERE _duplicate_key) AS q02,
            count(*) FILTER (WHERE _missing_submission_date) AS q03,
            count(*) FILTER (WHERE _missing_status) AS q04,
            count(*) FILTER (WHERE _missing_business_category) AS q05,
            count(*) FILTER (WHERE _invalid_coordinates) AS q06,
            count(*) FILTER (WHERE _date_order_issue) AS q07,
            count(*) FILTER (WHERE {rejected_condition}) AS rejected
        FROM classified
        """
    ).fetchall()[0]

    total_rows = metrics[0]
    rejected_rows = metrics[8]

    quality_records = []

    for index, (rule_id, description, action) in enumerate(
        REJECT_RULES + FLAG_RULES,
        start=1,
    ):
        quality_records.append({
            "_batch_id": batch_id,
            "rule_id": rule_id,
            "description": description,
            "evaluated_rows": total_rows,
            "affected_rows": metrics[index],
            "action": action,
            "recorded_at": datetime.now(timezone.utc),
        })

    quality_table = pa.Table.from_pylist(quality_records)

    # Exclude rejected rows and enrich the remaining records.
    silver_columns = ", ".join(
        f'b."{column}"'
        for column in BUSINESS_COLUMNS
        if column not in {"latitude", "longitude"}
    )

    existing_silver_registered = False

    if _table_exists(SILVER_PATH, options):
        existing = _read_delta(SILVER_PATH, options)
        connection.register("existing_silver", existing)
        existing_silver_registered = True

        first_seen_expression = """
            coalesce(
                e._first_seen_batch_id,
                b._batch_id
            ) AS _first_seen_batch_id
        """

        join_existing = """
            LEFT JOIN existing_silver e
              ON b.application_id = e.application_id
             AND b.business_unique_id = e.business_unique_id
        """
    else:
        first_seen_expression = (
            "b._batch_id AS _first_seen_batch_id"
        )
        join_existing = ""

    silver_query = f"""
        SELECT
            sha256(
                b.application_id || chr(31) || b.business_unique_id
            ) AS record_id,

            {silver_columns},

            sha256(trim(b.business_category))
                AS business_category_id,

            CASE
                WHEN b._invalid_coordinates THEN NULL
                ELSE b.latitude
            END AS latitude,

            CASE
                WHEN b._invalid_coordinates THEN NULL
                ELSE b.longitude
            END AS longitude,

            CASE
                WHEN b._date_order_issue THEN NULL
                ELSE date_diff(
                    'day',
                    b.submission_date,
                    b.date_closed
                )
            END AS processing_days,

            year(b.submission_date) AS submission_year,
            month(b.submission_date) AS submission_month,

            strftime(b.submission_date, '%Y-%m')
                AS submission_month_key,

            lower(trim(b.application_type)) = 'renewal'
                AS is_renewal,

            (
                b.license_number IS NOT NULL
                AND trim(b.license_number) <> ''
            ) AS has_license_number,

            b._invalid_coordinates AS has_invalid_coordinates,
            b._date_order_issue AS has_date_order_issue,

            CASE
                WHEN b.latitude IS NULL OR b.longitude IS NULL
                    OR b._invalid_coordinates
                    THEN FALSE
                WHEN b.latitude < 40 OR b.latitude > 41.5
                    OR b.longitude < -75 OR b.longitude > -72.5
                    THEN TRUE
                ELSE FALSE
            END AS is_outside_project_bbox,

            {first_seen_expression},

            b._batch_id AS _last_seen_batch_id,
            b._ingested_at AS _last_seen_at,

            b._source_file,
            b._ingested_at,
            b._batch_id

        FROM classified b
        {join_existing}
        WHERE NOT ({rejected_condition})
    """

    # The source projection deliberately uses the original longitude
    # and latitude values before replacing invalid coordinates.
    silver_source = connection.execute(
        silver_query
    ).to_arrow_table()

    # Update the category dimension using accepted Silver records.
    dimension_source = connection.execute(
        """
        SELECT DISTINCT
            business_category_id,
            business_category
        FROM (
            SELECT
                sha256(trim(business_category))
                    AS business_category_id,
                trim(business_category) AS business_category
            FROM classified
            WHERE NOT (
                _key_invalid
                OR _duplicate_key
                OR _missing_submission_date
                OR _missing_status
                OR _missing_business_category
            )
        )
        """
    ).to_arrow_table()

    _upsert_dimension(dimension_source, options)

    silver_result = {
        "operation": "SKIPPED",
        "inserted": 0,
        "updated": 0,
    }

    if silver_source.num_rows:
        silver_result = _write_or_merge_silver(
            silver_source,
            options,
        )

    _replace_batch_output(
        QUARANTINE_PATH,
        quarantine,
        batch_id,
        options,
    )

    _replace_batch_output(
        QUALITY_LOG_PATH,
        quality_table,
        batch_id,
        options,
    )

    target_version = None

    if _table_exists(SILVER_PATH, options):
        target = DeltaTable(
            get_s3_uri(SILVER_PATH),
            storage_options=options,
        )
        target_version = target.version()

    _record_lineage(
        batch_id=batch_id,
        source_version=bronze_version,
        target_version=target_version,
        operation=silver_result["operation"],
        source_rows=total_rows,
        accepted_rows=silver_source.num_rows,
        quarantined_rows=quarantine.num_rows,
        options=options,
    )

    _record_processed_batch(
        batch_id=batch_id,
        bronze_version=bronze_version,
        source_rows=total_rows,
        accepted_rows=silver_source.num_rows,
        quarantined_rows=quarantine.num_rows,
        options=options,
    )

    connection.unregister("batch_source")

    if existing_silver_registered:
        connection.unregister("existing_silver")

    return {
        "batch_id": batch_id,
        "source_rows": total_rows,
        "accepted_rows": silver_source.num_rows,
        "quarantined_rows": quarantine.num_rows,
        **silver_result,
    }


def run_silver_pipeline() -> list[dict]:
    """Process all unprocessed real Bronze batches in chronological order."""

    options = get_storage_options()

    if not _table_exists(BRONZE_PATH, options):
        raise RuntimeError("Bronze Delta table does not exist.")

    bronze_table = DeltaTable(
        get_s3_uri(BRONZE_PATH),
        storage_options=options,
    )

    bronze_version = bronze_table.version()
    bronze_data = bronze_table.to_pyarrow_table()

    connection = duckdb.connect(database=":memory:")
    connection.register("all_bronze", bronze_data)

    batch_rows = connection.execute(
        """
        SELECT
            _batch_id,
            min(_ingested_at) AS first_ingested_at
        FROM all_bronze
        WHERE _batch_id IS NOT NULL
          AND _batch_id <> ?
        GROUP BY _batch_id
        ORDER BY first_ingested_at, _batch_id
        """,
        [SCHEMA_DEMO_BATCH],
    ).fetchall()

    processed = _get_processed_batches(options)

    results = []

    for batch_id, _ in batch_rows:
        if batch_id in processed:
            print(f"Skipping already processed batch: {batch_id}")
            continue

        batch = connection.execute(
            """
            SELECT *
            FROM all_bronze
            WHERE _batch_id = ?
            """,
            [batch_id],
        ).to_arrow_table()

        print(f"Processing {batch_id}: {batch.num_rows:,} rows")

        result = _process_batch(
            connection=connection,
            batch_id=batch_id,
            batch=batch,
            bronze_version=bronze_version,
            options=options,
        )

        results.append(result)
        print(result)

    connection.close()

    return results