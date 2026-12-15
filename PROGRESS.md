# Project Progress

Last updated: 2026-12-07

## Phase 0 — Dataset investigation

Status: Completed

- Selected NYC License Applications as the project dataset.
- Inspected historical and recent source files.
- Compared schemas and weekly snapshots.
- Investigated duplicate application IDs.
- Examined archive/current dataset overlap.
- Identified source reconciliation and status interpretation issues.
- Inspected the local development environment.

The historical archive and older snapshots remain outside the initial pipeline scope.

## Phase 1 — Repository foundation

Status: Completed

- [x] Inspect project directory and source files.
- [x] Define repository structure.
- [x] Create initial directories and documentation.
- [x] Create project configuration and dependency files.
- [x] Configure `.gitignore`.
- [x] Verify Git exclusions for raw data and runtime files.
- [x] Initialise Git on the main branch.
- [x] Create initial commit.
- [x] Verify repository configuration.

## Phase 2 — Python environment

Status: Completed

- [x] Create the project virtual environment using Python 3.12.7.
- [x] Install required packages: `deltalake 1.6.6`, `duckdb 2.0.0`, `pyarrow 26.0.1`.
- [x] Install `python-dotenv 1.2.4`.
- [x] Install the project in editable mode.
- [x] Verify package imports and project imports.
- [x] Verify dependency consistency using `pip check`.
- [x] Confirm `.venv` is ignored by Git.
- [x] Remove UTF-8 BOMs from `pyproject.toml` and `requirements.txt`.

## Phase 3 — Local object storage (SeaweedFS)

Status: Completed

- [x] Verify Docker Engine and Docker Compose.
- [x] Pull and verify the pinned SeaweedFS 4.48 image.
- [x] Configure SeaweedFS through Docker Compose.
- [x] Expose the S3 endpoint on localhost only (`127.0.0.1:8333`).
- [x] Configure persistent storage using a Docker named volume.
- [x] Verify container startup and S3 endpoint availability.
- [x] Verify authenticated S3 access using local credentials.
- [x] Write a Delta Lake table to the SeaweedFS S3 bucket.
- [x] Read the Delta table and verify its contents.
- [x] Restart the SeaweedFS container and verify that the table remains readable.

Verification results:
- SeaweedFS image: `chrislusf/seaweedfs:4.48`
- S3 endpoint: `http://localhost:8333`
- Bucket: `lakehouse`
- Diagnostic table: `s3://lakehouse/_system/seaweedfs_connection_probe`
- Delta table version: `0`
- Rows recovered after restart: `2`
- Persistence test: PASSED

The deployment is a single-node local development setup, not a production high-availability configuration.

## Phase 4 — Bronze ingestion

Status: Complete

### Implementation

- [x] Define the 38-column Bronze Arrow schema.
- [x] Map the 35 source columns to the Bronze schema.
- [x] Implement explicit date and coordinate conversion.
- [x] Implement source metadata generation.
- [x] Configure Delta Lake access to SeaweedFS.
- [x] Implement partitioned Bronze Delta writes.
- [x] Add protection against accidental batch re-ingestion.
- [x] Add automated CSV reader and Bronze writer tests.
- [x] Ingest all four real source batches.

### Real ingestion results

| Batch | Source snapshot version | Rows |
|---|---:|---:|
| `batch_999` | 999 | 65,887 |
| `batch_1000` | 1000 | 65,886 |
| `batch_1001` | 1001 | 65,885 |
| `batch_1002` | 1002 | 65,877 |
| **Total** | | **263,535** |

### Bronze verification

- Delta table: `s3://lakehouse/bronze/license_applications`
- Delta version after real ingestion: 5.
- Columns after real ingestion: 38.
- Partition column: `_batch_id`.
- All four expected batches are present.
- All technical metadata columns have zero null values.
- Source filenames and UTC ingestion timestamps verified.
- Three duplicate application-ID groups preserved per batch.
- Original source records were not deduplicated in Bronze.

### Schema evolution demonstration

- [x] Implement a clearly identified simulated schema-evolution batch.
- [x] Append the new column using Delta Lake `schema_mode="merge"`.
- [x] Verify that all 263,535 original records contain NULL in the new column.
- [x] Verify that the two simulated records contain explicit values 0 and 1.
- [x] Verify the final 39-column schema and Delta version 6.

The four real source snapshots share the same 38-column schema.
Schema evolution was demonstrated using a separate simulated batch;
it was not a natural change in the source dataset.

Verification:
- Original real records: 263,535.
- Synthetic records: 2.
- Final Bronze table: 263,537 records, 39 columns.
- Delta version: 6.
- All original records have NULL in `demo_optional_score`.

### Automated verification

- [x] Project test suite: 10 passed, including CSV reader and Bronze writer tests.
- [x] `pip check`: no broken requirements found.
- [x] Real SeaweedFS Delta ingestion and independent read-back verified.

---

## Phase 5 — Silver

Status: Implemented; documentation, dedicated tests and finalisation in progress.

### Implementation

- [x] Confirm the composite business key:
      `application_id` + `business_unique_id`.
- [x] Generate a SHA-256-based technical `record_id`.
- [x] Implement the Silver Delta table, partitioned by `submission_year`.
- [x] Implement incremental batch processing.
- [x] Implement Delta MERGE using the composite business key.
- [x] Preserve `_first_seen_batch_id` and update last-seen metadata.
- [x] Implement the `dim_business_category` reference dimension.
- [x] Implement seven data quality rules.
- [x] Implement quarantine for rejected records.
- [x] Implement coordinate and date-order flags.
- [x] Implement derived columns.
- [x] Implement the processed-batch registry.
- [x] Implement the quality log.
- [x] Exclude `contact_phone` from Silver.
- [x] Exclude the synthetic `demo_optional_score` column from Silver.

### Quality rules

| Rule | Treatment |
|---|---|
| Q01 — Missing composite key | Reject |
| Q02 — Duplicate composite key within batch | Reject all rows in the duplicate group |
| Q03 — Missing submission date | Reject |
| Q04 — Missing status | Reject |
| Q05 — Missing business category | Reject |
| Q06 — Invalid, incomplete or (0, 0) coordinates | Flag and set coordinates to NULL |
| Q07 — Closure date before submission date | Flag and set `processing_days` to NULL |

### Processing results

| Batch | Source rows | Accepted | Quarantined | Q06 flags | Q07 flags |
|---|---:|---:|---:|---:|---:|
| `batch_999` | 65,887 | 65,887 | 0 | 8 | 41 |
| `batch_1000` | 65,886 | 65,886 | 0 | 8 | 42 |
| `batch_1001` | 65,885 | 65,885 | 0 | 8 | 43 |
| `batch_1002` | 65,877 | 65,877 | 0 | 8 | 44 |
| **Total** | **263,535** | **263,535** | **0** | **32** | **170** |

Q06 and Q07 totals represent batch-level occurrences, not distinct
applications across snapshots.

### Silver verification

- Silver table: `s3://lakehouse/silver/license_applications`.
- Rows: 68,885.
- Columns: 51.
- Composite keys: 68,885.
- Missing composite keys: 0.
- Duplicate composite keys: 0.
- Processed-batch registry: 4 entries.
- Quality log: 28 entries (7 rules × 4 batches).
- Reference dimension: 48 categories.
- No records from the four real batches were quarantined.

The first batch created the Silver table with 65,887 rows.
Subsequent MERGE operations inserted 2,998 new composite keys.
The final Silver table contains 68,885 distinct composite keys.

### Remaining work

- [ ] Review and finalise Silver documentation.
- [x] Implement the separate lineage log and backfill four verified records.
- [x] Verify source and target Delta version mappings against transaction history.
- [ ] Add and run automated Silver transformation tests.
- [ ] Commit the completed Silver implementation and documentation.

## Phase 6 — Gold

Status: Not started

- Define business aggregates.
- Implement at least three Gold tables.
- Implement affected-partition recalculation using overwrite predicates.
- Validate results.

## Phase 7 — Analytics

Status: Not started

- Query Gold using DuckDB.
- Complete 6–8 analytical scenarios.
- Produce SQL and CSV results or charts for each scenario.
- Include at least two scenarios demonstrating Lakehouse features.
- Interpret results and limitations.

## Phase 8 — Governance and demonstrations

Status: Not started

- Implement the quality journal.
- Implement the lineage journal.
- Implement the deletion registry.
- Generate the table catalogue.
- Complete the six mandatory demonstrations, including deletion across layers.

## Phase 9 — Validation and delivery

Status: Not started

- Automated end-to-end tests.
- Fresh-clone reproducibility test.
- Final technical documentation.
- Installation guide (4–8 pages).
- Presentation (15–20 slides, parts A and B).
- Five-minute demonstration video with seven timed shots.
- Final README and repository delivery.
- Final review.
