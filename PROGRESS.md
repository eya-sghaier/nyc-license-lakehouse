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

**Status: Implemented and verified; finalisation in progress.**

### Implementation

- [x] Composite business key: `application_id` + `business_unique_id`.
- [x] SHA-256-based technical `record_id`.
- [x] Silver Delta table partitioned by `submission_year`.
- [x] Incremental batch processing and processed-batch registry.
- [x] Delta MERGE using the composite business key.
- [x] First-seen and last-seen metadata.
- [x] `dim_business_category` reference dimension.
- [x] Seven data quality rules.
- [x] Quarantine handling for rejected records.
- [x] Coordinate and date-order flags.
- [x] Derived columns and quality log.
- [x] Separate lineage log.
- [x] Exclusion of `contact_phone` and synthetic `demo_optional_score`.

### Processing results

| Batch | Source rows | Accepted | Quarantined | Q06 flags | Q07 flags |
|---|---:|---:|---:|---:|---:|
| `batch_999` | 65,887 | 65,887 | 0 | 8 | 41 |
| `batch_1000` | 65,886 | 65,886 | 0 | 8 | 42 |
| `batch_1001` | 65,885 | 65,885 | 0 | 8 | 43 |
| `batch_1002` | 65,877 | 65,877 | 0 | 8 | 44 |
| **Total** | **263,535** | **263,535** | **0** | **32** | **170** |

Q06 and Q07 totals represent batch-level occurrences, not distinct applications across snapshots.

### Silver verification

- Silver rows: 68,885.
- Silver columns: 51.
- Unique composite keys: 68,885.
- Missing composite keys: 0.
- Duplicate composite keys: 0.
- Processed-batch registry: 4 entries.
- Quality log: 28 entries.
- Reference dimension: 48 categories.
- Quarantined real records: 0.
- Lineage records: 4, verified against Delta transaction history.

The first batch created Silver with 65,887 records. Subsequent MERGE operations inserted 2,998 new composite keys.

### Remaining work

- [ ] Add and run dedicated automated Silver transformation tests.
- [ ] Finalise the remaining Silver documentation.
- [ ] Commit the final Phase 5 changes.

## Phase 6 — Gold

**Status: Implemented and validated.**

- [x] Define four Gold aggregate tables.
- [x] Implement transformations using DuckDB SQL.
- [x] Implement partition-level overwrite using predicates.
- [x] Support schema evolution during Gold writes.
- [x] Validate annual aggregate totals against Silver.
- [x] Verify aggregate-key uniqueness.
- [x] Validate processing-time aggregates.

### Gold tables

| Table | Rows | Delta version |
|---|---:|---:|
| `applications_monthly` | 447 | 8 |
| `applications_by_category` | 848 | 7 |
| `applications_by_borough` | 374 | 7 |
| `processing_time` | 1,059 | 3 |

### Validation results

- Annual totals reconcile with Silver:
  - 2023: 20,192
  - 2024: 17,953
  - 2025: 23,336
  - 2026: 7,404
- Processing-time aggregates cover 64,406 valid records.
- Duplicate aggregate keys: 0.
- Invalid processing-time aggregates: 0.
- Final result: `GOLD VALIDATION PASSED`.

## Phase 7 — Analytics

**Status: Six analytical scenarios completed; feature scenarios and final documentation remain.**

- [x] Execute six analytical SQL scenarios using DuckDB.
- [x] Export six result CSV files.
- [x] Generate six visualisations.
- [x] Document SQL, results, interpretations and limitations for S01–S06.
- [ ] Incorporate schema evolution as S07.
- [ ] Incorporate correction through MERGE and time travel as S08.
- [ ] Complete the eight-scenario documentation and evidence review.

### Completed scenarios

1. Monthly application trends.
2. New applications vs renewals.
3. Top business categories.
4. Geographic distribution by borough.
5. Application statuses by license type.
6. Processing time by business category.

Result files are generated under `outputs/analysis/`; visualisations are generated under `outputs/visualizations/`.

## Phase 8 — Lakehouse demonstrations

**Status: Six mandatory demonstration types completed and verified.**

- [x] Schema evolution using synthetic data.
- [x] Correction through MERGE, audit and time travel.
- [x] RGPD deletion across Bronze, Silver and Gold.
- [x] Deletion registry and historical-read verification before VACUUM.
- [x] CHECK constraint and atomicity.
- [x] Delta transaction-history verification.
- [x] Compaction and Z-order measurement.

The demonstrations use isolated synthetic data. The optimization demonstration verified file-count reduction and row preservation; it did not measure query-speed improvement.

## Phase 9 — Governance

**Status: Implemented; final catalogue verification remains.**

- [x] Silver quality log.
- [x] Processed-batch registry.
- [x] Separate Silver lineage log.
- [x] Verification of four source-to-target version mappings.
- [x] Deletion registry in the RGPD demonstration.
- [x] Table-catalogue generator.
- [ ] Generate and inspect the final catalogue after all project tables are ready.

## Phase 10 — Validation and delivery

**Status: In progress.**

- [ ] Dedicated automated Silver transformation tests.
- [ ] Final technical documentation.
- [ ] Installation guide PDF (4–8 pages).
- [ ] Presentation (15–20 slides).
- [ ] Demonstration video (maximum 5 minutes, following the seven timed sections).
- [ ] Final README and reproducibility instructions.
- [ ] Repository content and secret-exclusion checks.
- [ ] Private GitHub repository and professor access.
- [ ] Final submission review.