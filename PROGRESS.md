# Project Progress

Last updated: 2026-12-15

**Overall status: Technical project completed and validated.**

## Phase 0 — Dataset Investigation

**Status: Completed**

- [x] Selected NYC License Applications as the project dataset.
- [x] Inspected historical and recent source files.
- [x] Compared schemas and weekly snapshots.
- [x] Investigated duplicate application IDs.
- [x] Examined archive/current dataset overlap.
- [x] Identified source reconciliation and status interpretation issues.
- [x] Inspected the local development environment.

The historical archive and older snapshots remain outside the initial pipeline scope.

## Phase 1 — Repository Foundation

**Status: Completed**

- [x] Defined the repository structure.
- [x] Created project directories and documentation.
- [x] Configured project dependencies and packaging.
- [x] Configured `.gitignore`.
- [x] Verified exclusions for raw data, credentials, and runtime files.
- [x] Initialized Git on the `main` branch.
- [x] Created the GitHub repository.
- [x] Committed and pushed the project to GitHub.

Repository: https://github.com/eya-sghaier/nyc-license-lakehouse

## Phase 2 — Python Environment

**Status: Completed**

- [x] Created the virtual environment using Python 3.12.7.
- [x] Installed Delta Lake 1.6.6.
- [x] Installed DuckDB 2.0.0.
- [x] Installed PyArrow 26.0.1.
- [x] Installed python-dotenv 1.2.4.
- [x] Installed the project in editable mode.
- [x] Verified package and project imports.
- [x] Verified dependency consistency using `pip check`.
- [x] Confirmed `.venv` is ignored by Git.
- [x] Removed UTF-8 BOMs from configuration files.

## Phase 3 — Local Object Storage (SeaweedFS)

**Status: Completed and verified**

- [x] Verified Docker Engine and Docker Compose.
- [x] Pulled and verified SeaweedFS 4.48.
- [x] Configured SeaweedFS through Docker Compose.
- [x] Exposed the S3 endpoint on localhost only (`127.0.0.1:8333`).
- [x] Configured persistent storage using a Docker named volume.
- [x] Verified container startup and S3 endpoint availability.
- [x] Verified authenticated S3 access.
- [x] Wrote and read a Delta Lake diagnostic table.
- [x] Restarted SeaweedFS and verified data persistence.

**Verification results:**

- Image: `chrislusf/seaweedfs:4.48`
- S3 endpoint: `http://localhost:8333`
- Bucket: `lakehouse`
- Diagnostic table: `s3://lakehouse/_system/seaweedfs_connection_probe`
- Delta version: 0
- Rows recovered after restart: 2
- Persistence test: PASSED

The deployment is a single-node local development setup, not a production high-availability configuration.

## Phase 4 — Bronze Ingestion

**Status: Completed and verified**

### Implementation

- [x] Defined the 38-column Bronze Arrow schema.
- [x] Mapped the 35 source columns to the Bronze schema.
- [x] Implemented explicit date and coordinate conversion.
- [x] Implemented source metadata generation.
- [x] Configured Delta Lake access to SeaweedFS.
- [x] Implemented partitioned Bronze Delta writes.
- [x] Added protection against accidental batch re-ingestion.
- [x] Added CSV reader and Bronze writer tests.
- [x] Implemented support for additional source columns.
- [x] Ingested all four real source batches.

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
- Initial columns: 38.
- Partition column: `_batch_id`.
- All four expected batches are present.
- Technical metadata columns verified.
- Original source records preserved without Bronze deduplication.

### Schema Evolution Demonstration

- [x] Implemented a simulated schema-evolution batch.
- [x] Appended a new column using Delta Lake `schema_mode="merge"`.
- [x] Verified that original records contain NULL in the new column.
- [x] Verified synthetic values 0 and 1.
- [x] Verified the final 39-column schema and Delta version 6.

**Final Bronze state:**

| Property | Value |
|---|---:|
| Real source records | 263,535 |
| Synthetic records | 2 |
| Total records | 263,537 |
| Columns | 39 |
| Delta version | 6 |

The four real source snapshots share the same original schema. Schema evolution was demonstrated through a separate synthetic batch.

## Phase 5 — Silver Transformations

**Status: Completed and verified**

### Implementation

- [x] Defined the composite key: `application_id` + `business_unique_id`.
- [x] Implemented SHA-256-based technical `record_id`.
- [x] Created the Silver Delta table partitioned by `submission_year`.
- [x] Implemented incremental batch processing.
- [x] Implemented processed-batch registry.
- [x] Implemented Delta MERGE using the composite key.
- [x] Added first-seen and last-seen metadata.
- [x] Created the `dim_business_category` reference dimension.
- [x] Implemented seven data quality rules.
- [x] Implemented quarantine handling.
- [x] Added coordinate and date-order flags.
- [x] Implemented derived columns and quality logging.
- [x] Implemented the separate lineage log.
- [x] Excluded `contact_phone` and synthetic `demo_optional_score` from Silver business data.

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

- Silver records: 68,885.
- Columns: 51.
- Unique composite keys: 68,885.
- Missing composite keys: 0.
- Duplicate composite keys: 0.
- Processed-batch registry: 4 entries.
- Quality log: 28 entries.
- Reference dimension: 48 categories.
- Rejected real records: 0.
- Lineage records: 4.

The first batch created Silver with 65,887 records. Subsequent MERGE operations inserted 2,998 new composite keys.

No quarantine Delta table was required because the four real batches produced no rejected records.

## Phase 6 — Gold Transformations

**Status: Completed and validated**

- [x] Defined four Gold aggregate tables.
- [x] Implemented transformations using DuckDB SQL.
- [x] Implemented partition-level overwrite using predicates.
- [x] Supported schema evolution during Gold writes.
- [x] Validated annual aggregate totals against Silver.
- [x] Verified aggregate-key uniqueness.
- [x] Validated processing-time aggregates.

### Gold tables

| Table | Rows | Delta version |
|---|---:|---:|
| `applications_monthly` | 447 | 8 |
| `applications_by_category` | 848 | 7 |
| `applications_by_borough` | 374 | 7 |
| `processing_time` | 1,059 | 3 |

### Validation results

Annual totals reconcile with Silver:

| Year | Applications |
|---|---:|
| 2023 | 20,192 |
| 2024 | 17,953 |
| 2025 | 23,336 |
| 2026 | 7,404 |

Additional checks:

- Processing-time aggregates cover 64,406 valid records.
- Duplicate aggregate keys: 0.
- Invalid processing-time aggregates: 0.
- Final result: `GOLD VALIDATION PASSED`.

## Phase 7 — Analytics

**Status: Completed**

- [x] Implemented six business-analysis scenarios using DuckDB SQL.
- [x] Implemented two additional Lakehouse feature scenarios.
- [x] Exported analytical result CSV files.
- [x] Generated visualizations.
- [x] Documented SQL queries, results, interpretations, and limitations.

### Eight scenarios

1. Monthly application trends.
2. New applications versus renewals.
3. Top business categories.
4. Geographic distribution by borough.
5. Application statuses by license type.
6. Processing time by business category.
7. Schema evolution and its impact.
8. Record correction using MERGE and time travel.

Results are generated under `outputs/analysis/`, and visualizations under `outputs/visualizations/`.

## Phase 8 — Lakehouse Demonstrations

**Status: Six mandatory demonstration types completed and verified**

- [x] Schema evolution using synthetic data.
- [x] Correction through MERGE, audit, and time travel.
- [x] RGPD deletion across Bronze, Silver, and Gold.
- [x] Deletion registry and historical-read verification before VACUUM.
- [x] CHECK constraint and transaction atomicity.
- [x] Delta transaction-history verification.
- [x] File compaction and Z-order measurement.

The demonstrations use isolated synthetic data where appropriate.

**Verified optimization results:**

- Compaction: 20 files reduced to 1, with all 20 records preserved.
- Z-order: 11 files reduced to 1, with all 30 records preserved.

The optimization demonstration measures file-count reduction and record preservation, not query-speed improvement.

The RGPD demonstration validates deletion behavior within isolated Delta tables. It does not establish full GDPR compliance across backups, external copies, or other storage systems.

## Phase 9 — Governance

**Status: Completed and verified**

- [x] Implemented Silver quality logging.
- [x] Implemented processed-batch registry.
- [x] Implemented separate Silver lineage logging.
- [x] Verified four source-to-target version mappings.
- [x] Implemented deletion registry for the RGPD demonstration.
- [x] Implemented the Delta table catalogue generator.
- [x] Generated and inspected the catalogue.
- [x] Verified catalogue metadata for 10 existing Delta tables.

The catalogue includes the configured tables' layer, path, Delta version, row count, and column count. Tables that do not exist, such as the unused quarantine table, are not created artificially.

## Phase 10 — Final Technical Verification

**Status: Completed**

- [x] Verified the Bronze ingestion results.
- [x] Verified Silver records, keys, quality results, and lineage.
- [x] Validated Gold aggregates against Silver.
- [x] Executed the eight analytical scenarios.
- [x] Executed and verified the six mandatory demonstration types.
- [x] Generated and inspected the table catalogue.
- [x] Completed technical documentation.
- [x] Updated the README and installation instructions.
- [x] Verified Git exclusions for credentials, raw datasets, and runtime files.
- [x] Committed and pushed the project to GitHub.

---

**Final technical status: COMPLETED.**