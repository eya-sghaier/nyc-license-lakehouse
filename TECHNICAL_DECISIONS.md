# Technical Decisions

This document records decisions, their rationale and their status.
Proposed decisions are not treated as implemented features.

## TD-001 — Repository root

Status: Decided

Use the existing Project directory as the Git repository root.

Rationale:
It already contains the assignment material, source dataset
and investigation directory.

## TD-002 — Local execution

Status: Decided

Use a local CPU-based environment with Docker.

Rationale:
The assignment does not require a cloud account, Spark or Java.

## TD-003 — Storage architecture

Status: Accepted

Use SeaweedFS as local S3-compatible object storage and Delta Lake
for transactional tables.

Rationale:
This satisfies the required local Lakehouse architecture.

## TD-004 — Preserve raw sources

Status: Decided

Keep original source files unchanged in the investigation/source area
and preserve source-specific records in Bronze.

Rationale:
Source reconciliation and historical comparisons require traceability.

## TD-005 — Duplicate application IDs

Status: Investigation finding

Do not assume application_id is unique.
Do not blindly remove duplicate records.

Rationale:
Recent snapshots contain duplicate-ID groups with differing
record attributes.

The Silver resolution strategy remains to be designed and tested.
Any provisional use of application_id as a merge key must be
limited to records shown to be unambiguous.

## TD-006 — Archive and current source reconciliation

Status: Investigation finding

Do not blindly concatenate the archive and current dataset.

Rationale:
Shared application IDs can have differing attributes, including
submission dates, business names and licence numbers.

The initial implementation will prioritise the four recent weekly
snapshots. Historical archive integration is deferred until the
recent-snapshot pipeline works.

The archive remains available as an investigated source and may
be integrated later if it adds sufficient value.

## TD-007 — Schema evolution demonstration

Status: Implemented

Decision:

Demonstrate schema evolution using a controlled synthetic batch because
the four selected real source snapshots share the same schema.

Implementation:
- Existing Bronze schema: 38 columns.
- New demonstration column: `demo_optional_score` (`int64`).
- Delta write uses `schema_mode="merge"`.
- Synthetic batch ID: `batch_schema_evolution_demo`.
- Synthetic source filename: `SIMULATED_SCHEMA_EVOLUTION.csv`.
- Two synthetic records were appended with values 0 and 1.

Verification:
- Original records: 263,535.
- Original records with NULL in the new column: 263,535.
- Synthetic records: 2.
- Synthetic values: 0 and 1.
- Final schema: 39 columns.
- Final Delta version: 6.
- Final total records: 263,537.

The demonstration is explicitly simulated. It does not represent
a naturally occurring source-schema change.

Rationale:

Demonstrate Delta Lake schema evolution and distinguish a missing
historical value (NULL) from an explicitly assigned zero.

## TD-008 — Git data exclusions

Status: Verified

Exclude raw CSV/XLSX datasets and runtime data from Git.
Preserve investigation scripts and documentation.

The raw CSV/XLSX and runtime data exclusions were checked using
git check-ignore. The initial commit was inspected to confirm
that raw datasets and course PDFs were not included.

The `.env` and `.venv` exclusions were also verified.

Rationale:
Avoid large data commits and accidental exposure of local
configuration while retaining useful reproducibility material.

## TD-009 — Batch model

Status: Proposed

Treat each downloaded weekly snapshot as a separate ingestion batch.
Preserve each source snapshot in Landing and retain its batch
identity in Bronze.

Silver will represent the reconciled analytical state using
incremental processing.

Rationale:
This allows successive snapshots to be processed and compared
without losing source history.

## TD-010 — Historical archive scope

Status: Deferred

Do not make historical archive integration a prerequisite for
the first working pipeline.

Rationale:
The four recent snapshots provide successive real batches and
allow the main ingestion and incremental-processing workflow
to be developed first.

## TD-011 — Physical deletion demonstration

Status: Planned

Use isolated synthetic records for the physical deletion and
VACUUM demonstration.

Capture evidence of logical deletion and historical retention
before performing physical cleanup.

Do not weaken retention safeguards on the main project tables
without a justified and documented reason.

Rationale:
The demonstration must show the difference between logical
deletion and physical removal while protecting the main dataset.
## TD-012 — Initial pipeline source scope

Status: Decided

Use exactly four successive versioned weekly snapshots as the
initial pipeline batches:

- Version 999 — 13 November 2026.
- Version 1000 — 20 November 2026.
- Version 1001 — 27 November 2026.
- Version 1002 — 4 December 2026.

The general current CSV/XLSX downloads are excluded.

The April snapshots and historical archive remain investigation-only
sources. The official data dictionary is retained as reference
documentation.

Rationale:
The four successive weekly snapshots provide real historical batches
for incremental ingestion and comparison. Keeping the initial pipeline
scope focused avoids mixing different source exports and historical
data models before the recent-snapshot pipeline is validated.

## TD-013 — Source metadata and integrity

Status: Implemented, subject to final verification

Record the actual file size, CSV row count and SHA-256 hash of every
retained CSV/XLSX source artifact in datasets/SOURCES.md.

Rationale:
This makes the local source artifacts identifiable and helps detect
accidental changes during development and delivery.

## TD-014 — SeaweedFS as local S3-compatible object storage

Status: Accepted

Decision:
Use SeaweedFS 4.48 in its Mini all-in-one configuration as the project's
local S3-compatible object storage.

Configuration:
- Docker image: `chrislusf/seaweedfs:4.48`
- S3 endpoint: `http://localhost:8333`
- Bucket: `lakehouse`
- Host binding: `127.0.0.1:8333`
- Persistent storage: Docker named volume mounted at `/data`
- Credentials: local `.env` file, excluded from Git
- Delta Lake storage access: delta-rs S3 storage options
- HTTP access is explicitly enabled for the local endpoint.
- Virtual-hosted-style requests are disabled.

Verification:
A diagnostic Delta table was successfully written and read through the
S3 endpoint. After restarting the SeaweedFS container, the same table
and its two records were successfully recovered.

Trade-off:
The single-container deployment is suitable for this local academic
project. It does not provide production-grade high availability.

## TD-015 — Bronze Delta table and batch ingestion

Status: Implemented

Decision:

Implement the Bronze ingestion layer in Python using PyArrow,
delta-rs and SeaweedFS S3-compatible object storage.

Source scope:
- Version 999 — 13 November 2026.
- Version 1000 — 20 November 2026.
- Version 1001 — 27 November 2026.
- Version 1002 — 4 December 2026.

Table:
- URI: `s3://lakehouse/bronze/license_applications`
- Format: Delta Lake
- Partition column: `_batch_id`
- Schema: 35 mapped source columns and 3 technical columns.

Technical metadata:
- `_source_file`: original source filename.
- `_ingested_at`: UTC ingestion timestamp.
- `_batch_id`: ingestion batch identifier.

Ingestion rules:
- Read source fields as strings before explicit type conversion.
- Convert date fields to Arrow `date32`.
- Convert latitude and longitude to `float64`.
- Preserve identifiers and address codes as strings.
- Convert empty source fields to null.
- Preserve source rows, including duplicate application IDs.
- Reject ingestion when the batch ID already exists.
- Append new batches to the existing Delta table.

Verification:
- Four real source batches successfully ingested.
- Total rows: 263,535.
- Bronze columns: 38.
- Partition column: `_batch_id`.
- All three technical metadata columns have zero null values.
- Each batch contains three duplicate application ID groups,
  with three additional duplicate rows.
- All expected source filenames and batch ingestion timestamps
  were verified.
- Automated tests: 10 passed.
- Real Delta writes and reads were verified against SeaweedFS.

Trade-offs and limitations:
- The batch ID guard prevents accidental sequential re-ingestion;
  concurrent ingestion is not supported.
- The source application ID is not treated as a globally unique key.
- Schema evolution will be demonstrated separately using a simulated
  later batch. It is not claimed to have occurred naturally in the
  four source snapshots.

## TD-016 — Silver transformation, quality rules and incremental MERGE

Status: Implemented

Decision:

Implement the Silver layer in Python using DuckDB SQL, PyArrow and
delta-rs. Process the four real Bronze batches incrementally and maintain
one current Silver record per composite business key.

Source table:
- URI: `s3://lakehouse/bronze/license_applications`
- Input: the four real batches, versions 999–1002.
- Bronze version at Silver processing time: 6.

Silver table:
- URI: `s3://lakehouse/silver/license_applications`
- Format: Delta Lake.
- Partition column: `submission_year`.
- Columns: 51.
- Current row count: 68,885.

Technical identifier:

Use `application_id` + `business_unique_id` as the composite business key.
Generate `record_id` as its SHA-256-based technical identifier.

`application_id` alone is not unique in the source. The composite key was
verified as complete and unique in all four real snapshots.

Incremental processing:

- Maintain a processed-batch registry at
  `s3://lakehouse/silver/_metadata/processed_batches`.
- Skip batches already registered.
- Create the Silver table from the first processed batch.
- Use Delta MERGE on the composite business key for subsequent batches.
- Preserve `_first_seen_batch_id` when a record is updated.
- Update last-seen metadata when a record is encountered again.
- Do not interpret absence from a later snapshot as a deletion.

Data quality:

Implement seven checks, recorded in
`s3://lakehouse/governance/quality_log`.

Rejection rules:
- Q01: missing composite business key.
- Q02: duplicate composite business key within a batch.
- Q03: missing submission date.
- Q04: missing application status.
- Q05: missing business category.

Flagging rules:
- Q06: incomplete, invalid, out-of-range or (0, 0) coordinates.
  Invalid coordinates are set to NULL; the record is retained.
- Q07: closure date preceding submission date.
  The record is retained and `processing_days` is set to NULL.

For Q02, all rows belonging to a duplicated composite-key group are
rejected. The implementation does not select an arbitrary winning row.
No such duplicate composite keys were found in the four real batches.

Quarantine:
- URI: `s3://lakehouse/silver/quarantine`.
- Rejected records are written to the quarantine table.
- No records from the four real batches were quarantined.

Reference dimension:
- URI: `s3://lakehouse/silver/dim_business_category`.
- 48 observed business categories.

Data minimisation:
- Exclude `contact_phone` from Silver.
- Exclude the synthetic Bronze-only `demo_optional_score` column.
- Preserve legitimate missing optional values as NULL, including
  missing license numbers, boroughs, address types and optional dates.

Verification:

| Batch | Source rows | Accepted | Quarantined | Q06 flags | Q07 flags |
|---|---:|---:|---:|---:|---:|
| batch_999 | 65,887 | 65,887 | 0 | 8 | 41 |
| batch_1000 | 65,886 | 65,886 | 0 | 8 | 42 |
| batch_1001 | 65,885 | 65,885 | 0 | 8 | 43 |
| batch_1002 | 65,877 | 65,877 | 0 | 8 | 44 |
| **Total** | **263,535** | **263,535** | **0** | **32** | **170** |

Q06 and Q07 totals count batch-level occurrences. They do not represent
distinct applications across the snapshots.

Final Silver verification:
- Rows: 68,885.
- Columns: 51.
- Composite keys: 68,885.
- Missing composite keys: 0.
- Duplicate composite keys: 0.
- Processed-batch registry entries: 4.
- Quality-log entries: 28 (7 rules × 4 batches).
- Reference dimension rows: 48.

The first batch created the Silver table with 65,887 rows.
The subsequent MERGE operations inserted 2,998 new keys.
The resulting table contains 68,885 distinct composite keys.

Trade-offs and limitations:

- The four snapshots are treated as successive observations, not as
  deletion instructions. A record missing from a later snapshot is
  therefore not automatically deleted.
- Q06 and Q07 retain flagged records rather than rejecting them.
- The quality log and separate table-to-table lineage log are implemented.
- Four lineage records were backfilled and verified against Delta transaction
  history. The backfill's `recorded_at` represents the backfill time,
  not the original Silver processing time.
- The lineage records identify Bronze version 6 as the source snapshot
  and Silver versions 0–3 as the corresponding target commits.
- Automatic lineage creation for a newly processed batch has been
  implemented in the pipeline but has not yet been verified through
  a new end-to-end batch execution.
- The current batch registry records the Bronze table version observed
  during Silver processing. It does not identify the original commit
  version at which each source batch was first ingested.
- The implementation assumes a single writer for the affected tables.

Lineage verification:

| Batch | Source version | Target version | Operation |
|---|---:|---:|---|
| batch_999 | 6 | 0 | CREATE |
| batch_1000 | 6 | 1 | MERGE |
| batch_1001 | 6 | 2 | MERGE |
| batch_1002 | 6 | 3 | MERGE |

The target versions were matched against the Silver Delta transaction history.
- Lineage table: `s3://lakehouse/governance/silver_lineage`.
- Verified records: 4.

## TD-017 — Gold aggregation and partition-level refresh

**Status: Implemented and validated**

### Decision

Implement the Gold layer using DuckDB SQL for aggregation and delta-rs for writing Delta tables.

Gold is derived from the current Silver table:

- Source: `s3://lakehouse/silver/license_applications`
- Source records: 68,885
- Source columns: 51

### Aggregate tables

Create four Gold tables:

| Table | Purpose | Partition |
|---|---|---|
| `gold/applications_monthly` | Monthly application counts by application type, renewal indicator and status | `submission_year` |
| `gold/applications_by_category` | Application counts by business category, license type, application type, renewal indicator and status | `submission_year` |
| `gold/applications_by_borough` | Application counts by borough, license type, application type, renewal indicator and status | `submission_year` |
| `gold/processing_time` | Completed application counts and processing-time statistics | `submission_year` |

### Refresh strategy

- Calculate aggregates separately for each submission year.
- Create each table on its initial write.
- For an existing table, overwrite only the affected year using a partition predicate.
- Use schema merging when writing to an existing Gold table.

This avoids replacing unaffected years during a targeted refresh.

### Validation

The four Gold tables were built and validated against Silver.

- Monthly applications: 447 rows.
- Applications by category: 848 rows.
- Applications by borough: 374 rows.
- Processing time: 1,059 rows.
- Annual totals in the first three aggregate tables reconcile with Silver for 2023–2026.
- Processing-time aggregates cover 64,406 valid records.
- Duplicate aggregate keys: 0.
- Invalid processing-time aggregates: 0.

Final validation result: `GOLD VALIDATION PASSED`.

### Trade-offs and limitations

- The current implementation loads the Silver table into an Arrow table before running DuckDB aggregations. This is suitable for the current dataset but requires memory proportional to the loaded data.
- The four Gold tables are written independently. There is no single transaction covering all four writes.
- A failure during a multi-table refresh may leave some Gold tables updated while others remain unchanged.
- Processing is designed for a single writer.