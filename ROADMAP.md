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

**Status: Implemented and verified; finalisation in progress.**

- [x] Reconcile source schemas and profile the four batches.
- [x] Define the composite business key: `application_id` + `business_unique_id`.
- [x] Generate a SHA-256-based technical identifier.
- [x] Implement Silver Delta, partitioned by `submission_year`.
- [x] Implement incremental processing and the processed-batch registry.
- [x] Implement Delta MERGE on the composite business key.
- [x] Preserve first-seen metadata and update last-seen metadata.
- [x] Implement the business-category reference dimension.
- [x] Implement seven data quality rules.
- [x] Implement quarantine handling for rejected records.
- [x] Implement coordinate and date-order flags.
- [x] Implement derived columns and the quality log.
- [x] Implement the separate Silver lineage log and verify its four records.
- [x] Exclude `contact_phone` and synthetic `demo_optional_score` from Silver.
- [x] Verify all four real batches and the final Silver table.
- [x] Add and run dedicated automated Silver transformation tests.
- [x] Finalise the remaining Silver documentation.
- [x] Commit the final Phase 5 changes.

Verified results:

- 263,535 source observations processed.
- 68,885 current Silver records and unique composite keys.
- 0 missing composite keys and 0 duplicate composite keys.
- 0 quarantined records from the four real batches.
- 28 quality-log entries.
- 48 reference-dimension rows.
- 4 verified lineage records.

## Phase 6 — Gold

**Status: Implemented and validated.**

- [x] Define four business aggregate tables.
- [x] Implement Gold transformations using DuckDB SQL.
- [x] Implement partition-level overwrite using a predicate.
- [x] Support schema evolution when writing Gold tables.
- [x] Validate aggregate results against Silver.
- [x] Verify aggregate-key uniqueness and processing-time consistency.

Gold tables:

- `gold/applications_monthly`
- `gold/applications_by_category`
- `gold/applications_by_borough`
- `gold/processing_time`

Verified results:

- Monthly applications: 447 rows.
- Applications by category: 848 rows.
- Applications by borough: 374 rows.
- Processing time: 1,059 rows.
- Annual totals reconcile with Silver for all four years.
- Processing-time aggregates cover 64,406 valid records.
- No duplicate aggregate keys or invalid processing-time aggregates.
- Gold validation passed.

## Phase 7 — Analysis scenarios

**Status: Six analytical scenarios completed; two lakehouse-feature scenarios need to be incorporated into the scenario documentation.**

- [x] Define the four main business questions.
- [x] Implement and execute six DuckDB SQL analysis scenarios.
- [x] Export the six scenario results as CSV files.
- [x] Generate six corresponding visualisations.
- [x] Document SQL, results, interpretations and limitations for S01–S06.
- [ ] Add S07: schema evolution and its impact.
- [ ] Add S08: correction through MERGE and time travel.
- [ ] Ensure all eight scenarios have documented evidence, interpretation and limitations.

Scenarios:

- S01 — Monthly application trends.
- S02 — New applications vs renewals.
- S03 — Top business categories.
- S04 — Geographic distribution by borough.
- S05 — Application statuses by license type.
- S06 — Processing time by business category.
- S07 — Schema evolution.
- S08 — Correction using MERGE and time travel.

## Phase 8 — Lakehouse demonstrations

**Status: Six mandatory demonstration types completed and verified.**

- [x] Schema evolution using a clearly labelled synthetic batch.
- [x] Correction through Bronze and Silver MERGE, with audit and time travel.
- [x] RGPD deletion across Bronze, Silver and Gold, including deletion registry and VACUUM verification.
- [x] CHECK constraint and atomicity demonstration.
- [x] Delta transaction-history verification.
- [x] Compaction and Z-order measurement.

All demonstrations use isolated synthetic data and dedicated demonstration paths where applicable. The RGPD demonstration is not a claim of complete GDPR compliance or a production deletion procedure.

## Phase 9 — Governance

**Status: Implemented; final catalogue verification remains.**

- [x] Implement the Silver quality log.
- [x] Implement the processed-batch registry.
- [x] Implement the separate Silver lineage log.
- [x] Verify the four source-to-target Delta version mappings.
- [x] Implement the deletion registry in the RGPD demonstration.
- [x] Implement the automatic table-catalogue generator.
- [ ] Generate and inspect the final catalogue after all project tables are ready.

## Phase 10 — Deliverables

**Status: In progress.**

- [ ] Finalise the README and technical documentation.
- [ ] Complete the installation guide PDF (4–8 pages).
- [ ] Prepare the presentation (15–20 slides).
- [ ] Prepare and record the demonstration video (maximum 5 minutes).
- [ ] Verify the repository contents and reproducibility instructions.
- [ ] Publish the project in a private GitHub repository.
- [ ] Give the professor access to the repository as instructed.
- [ ] Perform the final submission review.
