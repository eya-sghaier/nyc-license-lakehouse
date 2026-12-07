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

Status: In progress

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

| Batch | Source version | Rows |
|---|---:|---:|
| `batch_999` | 999 | 65,887 |
| `batch_1000` | 1000 | 65,886 |
| `batch_1001` | 1001 | 65,885 |
| `batch_1002` | 1002 | 65,877 |
| **Total** | | **263,535** |

### Bronze verification

- Delta table: `s3://lakehouse/bronze/license_applications`
- Current Delta version after real ingestion: 5.
- Columns: 38.
- Partition column: `_batch_id`.
- All four expected batches are present.
- All technical metadata columns have zero null values.
- Source filenames and UTC ingestion timestamps verified.
- Three duplicate ID groups preserved per batch.
- Original source records were not deduplicated in Bronze.
- Delta version after the schema evolution demonstration: 6.
- Final Bronze schema: 39 columns, including `demo_optional_score`.
- Final Bronze row count: 263,537 (263,535 real records and 2 synthetic records).

### Automated verification

- CSV reader and Bronze writer tests: 10 passed.
- `pip check`: no broken requirements found.
- Real SeaweedFS Delta ingestion and independent read-back: passed.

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
- Original records: 263,535.
- Synthetic records: 2.
- Final Bronze table: 263,537 records, 39 columns.
- Delta version: 6.
- All original records have NULL in the new column.

### Remaining work

- [ ] Review and finalise Phase 4 documentation.
- [ ] Run final checks and commit Phase 4.

## Phase 5 — Silver

Status: Not started

- Reconcile source records and define cleaning rules.
- Define technical identifiers and deduplication strategy.
- Implement the reference dimension.
- Implement at least five data quality checks.
- Implement quarantine.
- Implement derived columns.
- Implement incremental APPEND and MERGE.
- Record quality and lineage metrics.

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
