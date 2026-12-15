# Bronze Layer — Schema Specification

## 1. Source

- Dataset: NYC DCWP License Applications
- Dataset ID: ptev-4hud
- Input batches: versions 999, 1000, 1001 and 1002
- Source format: CSV
- Original source columns: 35
- Original Bronze columns: 38
- Additional source columns are accepted during ingestion and stored as strings.


## 2. Type conventions

- Identifiers and codes are strings, even when they contain only digits.
- Dates are stored as Arrow date32.
- Coordinates are stored as float64.
- Empty source values are represented as null.
- No source rows are removed or deduplicated during Bronze ingestion.
- Original CSV files are never modified.

## 3. Source-to-Bronze mapping

| Source column | Bronze column | Data type |
|---|---|---|
| application_id | application_id | string |
| license_number | license_number | string |
| license_type | license_type | string |
| submission_date | submission_date | date32 |
| business_name | business_name | string |
| status | status | string |
| date_closed | date_closed | date32 |
| longitude | longitude | float64 |
| census_tract_2010_ | census_tract_2010 | string |
| census_block_2010_ | census_block_2010 | string |
| latitude | latitude | float64 |
| application_type | application_type | string |
| building_number | building_number | string |
| street | street | string |
| street_2 | street_2 | string |
| unit_type | unit_type | string |
| unit | unit | string |
| bbl | bbl | string |
| city | city | string |
| state | state | string |
| zip | zip | string |
| contact_phone | contact_phone | string |
| bin | bin | string |
| community_board | community_board | string |
| business_category | business_category | string |
| temp_op_letter_issued | temp_op_letter_issued | date32 |
| street3 | street_3 | string |
| business_unique_id | business_unique_id | string |
| nta | nta | string |
| temp_op_letter_expiration | temp_op_letter_expiration | date32 |
| council_district | council_district | string |
| address_type | address_type | string |
| intake_channel | intake_channel | string |
| borough | borough | string |
| dba_trade_name | dba_trade_name | string |

## 4. Technical metadata columns

| Column | Data type | Description |
|---|---|---|
| _source_file | string | Original CSV filename |
| _ingested_at | timestamp[us, UTC] | UTC timestamp assigned during ingestion |
| _batch_id | string | Identifier of the ingested source batch |

The ingestion timestamp is assigned once per batch, so all rows from
the same ingestion run share the same value.

## 5. Bronze storage conventions

- Format: Delta Lake
- Storage: SeaweedFS S3-compatible object storage
- Table location: s3://lakehouse/bronze/license_applications
- Partition column: _batch_id

Each source batch is ingested independently and remains identifiable
through its batch ID and source filename.

## 6. Data preservation rules

Bronze is a historical representation of the ingested source data,
not a cleaned analytical dataset.

Therefore:

- Duplicate application IDs are preserved.
- Missing values remain null.
- Zero and suspicious coordinates are preserved.
- Source status values are preserved without reinterpretation.
- No assumption is made that Approved, Closed, Denied or Withdrawn
  are interchangeable.
- Data quality checks and quarantine decisions belong to Silver.

## 7. Known source limitations

- application_id is not assumed to be a globally unique business key.
- Coordinate completeness is limited in the source.
- Some records outside NYC have legitimate addresses.
- Some NYC borough records have suspicious coordinates or address
  inconsistencies.
- These anomalies must be assessed in Silver rather than silently
  corrected during ingestion.

## 8. Schema evolution

The four selected source snapshots share the same 35-column source schema.

The CSV reader requires all original source columns but accepts additional columns introduced by a later source file. Additional columns are preserved as strings, while the original columns retain their defined Bronze types.

The Delta write uses `schema_mode="merge"` to incorporate new columns into an existing Bronze table.

A separate schema-evolution demonstration was completed using synthetic data because the four real snapshots do not contain a natural schema change.

The demonstration added the synthetic column `demo_optional_score` with type `int64` and two synthetic records.

Bronze evolved from 38 to 39 columns, and its Delta version advanced from 5 to 6. The original 263,535 records were preserved, with NULL values in the newly introduced column.

The synthetic batch is excluded from normal Silver processing and business analysis.
