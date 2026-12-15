# Technical Decisions

This document records the main technical decisions, their rationale, and relevant trade-offs. Proposed decisions are not treated as implemented features.

## TD-001 — Repository root

**Status:** Decided

Use the existing Project directory as the Git repository root to keep source code, documentation, and project material together.

## TD-002 — Local execution

**Status:** Decided

Use a local CPU-based environment with Docker. A cloud account, Spark cluster, or Java installation is not required.

## TD-003 — Storage architecture

**Status:** Accepted

Use SeaweedFS for local S3-compatible object storage and Delta Lake for transactional tables.

This provides the storage foundation for the local Lakehouse.

## TD-004 — Preserve raw sources

**Status:** Decided

Keep original source files unchanged in `datasets/` and preserve source records in Bronze.

This ensures source traceability and allows historical comparisons.

## TD-005 — Application identity

**Status:** Implemented

Do not treat `application_id` as a unique identifier.

Use the composite key `application_id` + `business_unique_id` to identify records in Silver. This was verified as complete and unique across the four selected snapshots.

**Rationale:** Duplicate application IDs can refer to different businesses and must not be removed blindly.

## TD-006 — Historical archive scope

**Status:** Deferred

Exclude the historical archive and April snapshots from the initial pipeline. Focus on the four successive weekly snapshots selected for the project.

**Rationale:** Archive and current exports can contain conflicting records and different data characteristics. Integrating them requires a separate reconciliation strategy.

## TD-007 — Schema evolution demonstration

**Status:** Implemented

Demonstrate schema evolution through a controlled synthetic Bronze batch because the four real snapshots share the same schema.

- Add `demo_optional_score` (`int64`) using Delta schema merging.
- Append two synthetic records with values `0` and `1`.
- Keep the demonstration batch excluded from normal Silver processing and business analysis.

The demonstration illustrates how existing records receive `NULL` for a newly introduced column. It does not represent a natural source-schema change.

## TD-008 — Git data exclusions

**Status:** Verified

Exclude raw datasets, runtime data, `.env`, and `.venv` from Git. Keep source code, investigation scripts, and documentation version-controlled.

**Rationale:** Avoid committing large datasets or local configuration while preserving reproducibility.

## TD-009 — Batch model

**Status:** Implemented

Treat each weekly snapshot as a separate ingestion batch. Read the retained source files directly from `datasets/` and preserve their batch identity in Bronze.

Silver maintains the reconciled analytical state through incremental processing.

## TD-010 — Initial pipeline source scope

**Status:** Decided

Use exactly four successive versioned snapshots:

- Version 999 — 13 November 2026.
- Version 1000 — 20 November 2026.
- Version 1001 — 27 November 2026.
- Version 1002 — 4 December 2026.

Exclude general current downloads from the pipeline. Retain the April snapshots, historical archive, and official data dictionary for investigation or reference.

## TD-011 — Source metadata and integrity

**Status:** Verified

Record the file size, CSV row count, and SHA-256 hash of each retained source artifact in `datasets/SOURCES.md`.

This helps identify source files and detect accidental modifications.

## TD-012 — SeaweedFS configuration

**Status:** Implemented

Use SeaweedFS 4.48 in a local Docker container.

- S3 endpoint: `http://localhost:8333`
- Bucket: `lakehouse`
- Host binding: `127.0.0.1:8333`
- Persistent Docker volume for storage.
- Credentials stored in `.env`, excluded from Git.
- Delta Lake accesses storage through delta-rs S3 options.

Storage persistence was verified across container restarts.

**Trade-off:** The single-container configuration is suitable for this academic project but does not provide production-grade high availability.

## TD-013 — Bronze ingestion

**Status:** Implemented

Implement Bronze ingestion in Python using PyArrow, delta-rs, and SeaweedFS.

Store the four real batches in `bronze/license_applications`, partitioned by `_batch_id`.

Preserve source records and add technical metadata:

- `_source_file`
- `_ingested_at`
- `_batch_id`

Read source fields as strings before explicit type conversion. Preserve identifiers as strings and retain duplicate application IDs.

**Trade-off:** The batch-existence check prevents sequential re-ingestion but does not support concurrent writers.

## TD-014 — Silver transformation and quality

**Status:** Implemented

Use Python, DuckDB SQL, PyArrow, and delta-rs to build an incremental Silver layer.

- Use `application_id` + `business_unique_id` as the business key.
- Use a SHA-256-based `record_id` as the technical identifier.
- Use Delta MERGE to update existing records and insert new ones.
- Preserve first-seen metadata and track subsequent observations.
- Do not interpret absence from a later snapshot as deletion.

Implement seven quality checks: five rejection rules and two flagging rules. Rejected records are directed to quarantine; flagged records remain in Silver.

Exclude `contact_phone` and the Bronze-only synthetic schema-evolution column from Silver.

**Trade-offs and limitations:**
- The four real batches produced no quarantined records.
- Quality and lineage records are stored in separate Delta tables.
- The implementation assumes a single writer.
- Multi-table Silver updates are not one atomic transaction.
- Historical lineage records were verified against Delta transaction history; automatic lineage creation has been implemented but not yet verified through a new end-to-end batch execution.

## TD-015 — Gold aggregation and refresh

**Status:** Implemented and validated

Use DuckDB SQL for aggregation and delta-rs for writing four Gold Delta tables:

- `gold/applications_monthly`
- `gold/applications_by_category`
- `gold/applications_by_borough`
- `gold/processing_time`

Partition tables by `submission_year`. Refresh only the affected year using a partition predicate, rather than replacing unaffected years.

**Trade-offs and limitations:**
- Silver is currently loaded into memory as an Arrow table before aggregation.
- Gold tables are written independently, so a failed refresh may leave some tables updated and others unchanged.
- Processing assumes a single writer.

All four tables passed validation against Silver.

## TD-016 — Analytics

**Status:** Implemented

Use DuckDB SQL to execute eight analytical scenarios covering application trends, renewals, categories, boroughs, statuses, processing times, schema evolution, and correction using MERGE and time travel.

Export analytical results to CSV files under `outputs/analysis`.

## TD-017 — Isolated Lakehouse demonstrations

**Status:** Implemented

Use isolated synthetic data to demonstrate correction and time travel, transaction history, CHECK constraints and atomicity, logical and physical deletion with VACUUM, and file optimization through compaction and Z-ordering.

Keep these demonstrations separate from the real project dataset to avoid modifying or weakening its data and retention safeguards.

**Trade-off:** The zero-retention VACUUM operation is used only in the isolated demonstration and is not suitable as a production retention policy.