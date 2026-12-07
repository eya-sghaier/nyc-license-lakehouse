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

Status: In progress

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

The schema evolution demonstration used a clearly identified simulated
batch. It was not presented as a natural change in the source dataset.

## Phase 5 — Silver
Status: Not started

- Reconcile source schemas.
- Define cleaning and standardisation rules.
- Implement technical identifiers and deduplication.
- Implement the reference dimension.
- Implement at least five quality checks.
- Implement quarantine.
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

- Quality journal.
- Lineage journal.
- Deletion registry.
- Table catalogue.
- Complete six mandatory demonstrations, including deletion across layers.

## Phase 9 — Validation and delivery
Status: Not started

- Automated tests.
- Fresh-clone reproducibility test.
- Final technical documentation.
- Installation guide (4–8 pages).
- Presentation (15–20 slides, parts A and B).
- Five-minute demonstration video with seven timed shots.
- Final README and repository delivery.
- Final review.