# Project Roadmap

## Phase 0 — Investigation and preparation
Status: Completed

- [x] Select and investigate the dataset.
- [x] Inspect source schemas and dictionary.
- [x] Compare historical and recent snapshots.
- [x] Investigate duplicates and archive overlap.
- [x] Inspect the development environment.

## Phase 1 — Repository foundation
Status: Completed

- [x] Inspect project directory.
- [x] Decide repository root and structure.
- [x] Create initial directories and documentation.
- [x] Configure .gitignore.
- [x] Verify Git exclusions.
- [x] Initialise Git and create initial commit.


## Phase 2 — Python environment
Status: Completed

- [x] Verify required package versions and compatibility.
- [x] Create project virtual environment.
- [x] Install pinned dependencies.
- [x] Verify imports and versions.
- [x] Document installation.

## Phase 3 — Local object storage

Status: Completed

- [x] Configure SeaweedFS using Docker Compose.
- [x] Configure persistent storage.
- [x] Verify local S3 connectivity.
- [x] Verify authenticated Delta Lake write/read operations.
- [x] Verify persistence after container restart.

## Phase 4 — Bronze

Status: Complete

- [x] Audit the four source batches and verify their schemas.
- [x] Inspect the official data dictionary and document source-field mappings.
- [x] Define the 38-column Bronze schema and type conventions.
- [x] Implement CSV reading and Arrow type conversion.
- [x] Configure Delta Lake storage access through SeaweedFS.
- [x] Implement Bronze Delta ingestion, partitioned by `_batch_id`.
- [x] Prevent accidental re-ingestion of an existing batch ID.
- [x] Ingest all four real source batches.
- [x] Verify row counts, schema, partitioning and technical metadata.
- [x] Verify preservation of duplicate application IDs.
- [x] Add automated tests for CSV reading and Bronze writing.
- [x] Demonstrate simulated schema evolution and verify old-batch NULL values.

The four real source snapshots share the same 38-column schema.
The schema evolution demonstration used a separate, clearly identified
simulated batch. It was not presented as a natural change in the source.

Final Bronze state:
- 263,537 rows: 263,535 real records and 2 synthetic records.
- 39 columns.
- Delta version 6.

## Phase 5 — Silver

Status: Implemented; finalisation in progress.

- [x] Reconcile source schemas and profile the four batches.
- [x] Define the composite business key:
      `application_id` + `business_unique_id`.
- [x] Generate a SHA-256-based technical identifier.
- [x] Implement the Silver Delta table partitioned by `submission_year`.
- [x] Implement incremental processing using a processed-batch registry.
- [x] Implement Delta MERGE on the composite business key.
- [x] Preserve first-seen metadata and update last-seen metadata.
- [x] Implement the `dim_business_category` reference dimension.
- [x] Implement seven data quality rules.
- [x] Implement quarantine for rejected records.
- [x] Implement coordinate and date-order flags.
- [x] Implement derived columns.
- [x] Implement the quality log.
- [x] Exclude `contact_phone` and synthetic `demo_optional_score` from Silver.
- [x] Verify all four real batches against the Silver table.
- [x] Implement and verify the separate lineage log.

Verified results:
- 263,535 source observations processed.
- 68,885 current Silver records.
- 68,885 unique composite keys.
- 0 missing composite keys.
- 0 duplicate composite keys.
- 0 quarantined records.
- 28 quality-log entries.
- 48 reference-dimension rows.

Remaining:
- [ ] Finalise Silver documentation.
- [ ] Add and run automated Silver transformation tests.
- [ ] Commit Phase 5.

## Phase 6 — Gold

Status: Not started

- [ ] Define at least three business aggregate tables.
- [ ] Implement Gold transformations using DuckDB SQL.
- [ ] Implement partition-level overwrite with a predicate.
- [ ] Verify aggregate results against Silver.

## Phase 7 — Analysis scenarios

Status: Not started

- [ ] Define 6–8 business questions.
- [ ] Write and execute one SQL query per scenario.
- [ ] Save each scenario's result as CSV or a chart.
- [ ] Write a business interpretation for each result.
- [ ] Include at least two scenarios demonstrating lakehouse features.

## Phase 8 — Lakehouse demonstrations

Status: Partially complete

- [x] Schema evolution.
- [ ] Correction through Bronze and Silver MERGE, with before/after
      comparison using time travel.
- [ ] RGPD deletion across all layers, including deletion registry
      and VACUUM verification.
- [ ] CHECK constraint and atomicity demonstration.
- [ ] Delta transaction-history demonstration.
- [ ] Compaction and Z-order measurement.

## Phase 9 — Governance

Status: Partially complete

- [x] Silver quality log.
- [x] Silver processed-batch registry.
- [x] Separate lineage log recording source and target table versions.
- [ ] Automatically generated table catalogue.
- [ ] Deletion registry for the RGPD demonstration.

## Phase 10 — Deliverables

Status: Not started

- [ ] Installation guide PDF (4–8 pages).
- [ ] Presentation (15–20 slides).
- [ ] Demonstration video (maximum 5 minutes).
- [ ] Final README and reproducibility checks.