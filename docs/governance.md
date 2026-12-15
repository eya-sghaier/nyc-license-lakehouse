# Lakehouse Governance

## 1. Overview

The lakehouse includes governance mechanisms to monitor data quality, track pipeline processing, maintain lineage information and document the available Delta tables.

The main components are:

| Component | Purpose | Implementation |
|---|---|---|
| Quality log | Records evaluated quality rules and affected rows | `governance/quality_log` |
| Processed-batch registry | Tracks batches processed by Silver | `silver/_metadata/processed_batches` |
| Lineage | Links Bronze source versions to Silver target versions | `governance/silver_lineage` |
| Deletion registry | Records deletion operations in the RGPD demonstration | Isolated demonstration table |
| Table catalogue | Stores metadata about configured lakehouse tables | `governance/table_catalog` |

## 2. Quality monitoring

Seven quality rules (Q01–Q07) are evaluated during Silver processing.

Their definitions, rejection policies and detailed results are documented in `docs/decisions/silver_quality_rules.md`.

The quality log contains 28 records: seven rules evaluated across four real batches.

For the four processed batches:
- No real records were rejected.
- No records were written to quarantine.
- Coordinate and date-order anomalies were flagged rather than rejected.

The quality log records the rule, evaluated row count, affected row count and associated batch information.

## 3. Processing registry

The processed-batch registry records batches successfully processed by the Silver pipeline.

It includes:
- Batch identifier.
- Bronze source version.
- Source, accepted and quarantined row counts.
- Processing timestamp.

Four real batches are recorded.

The registry allows the pipeline to identify batches already processed and avoid processing them again during normal incremental execution.

## 4. Data lineage

The Silver lineage table records the relationship between Bronze and Silver versions for each processed batch.

| Batch | Bronze version | Silver version | Operation |
|---|---:|---:|---|
| batch_999 | 6 | 0 | CREATE |
| batch_1000 | 6 | 1 | MERGE |
| batch_1001 | 6 | 2 | MERGE |
| batch_1002 | 6 | 3 | MERGE |

Four lineage records were verified.

**Important:** These lineage records were backfilled. Their `recorded_at` timestamps represent the backfill time, not the original processing time. The original processing timestamps are available in the processed-batch registry.

The Bronze source version is the version observed during Silver processing. It does not necessarily represent the exact historical moment when the source batch first arrived.

## 5. Deletion registry

The RGPD demonstration uses a separate deletion registry.

It records three deletion operations corresponding to the synthetic subject's removal from Bronze, Silver and Gold.

This registry belongs to the isolated demonstration. It should not be interpreted as a complete production-wide deletion management system.

The procedure and its limitations are documented in `docs/demonstrations/rgpd_deletion.md`.

## 6. Table catalogue

The catalogue generator is implemented in:

`scripts/generate_catalog.py`

It reads metadata for configured Delta tables and writes the resulting catalogue to:

`governance/table_catalog`

The catalogue includes:
- Table name and layer.
- Storage path and URI.
- Delta version.
- Row and column counts.
- Column metadata.
- Table description.
- Generation timestamp.

The generator uses a predefined list of tables. It skips configured tables that do not exist; it does not automatically discover every Delta table in storage.

**Verification: PASSED**

The catalogue was successfully generated at `s3://lakehouse/governance/table_catalog`.

The final run catalogued 10 existing Delta tables:
- Bronze: 1
- Silver: 2
- Gold: 4
- Governance: 3

The catalogue includes the verified Delta versions, row counts and column counts of these tables.

The configured quarantine table was not found. This is expected because no real records were rejected and no quarantine table was created.

## 7. Limitations

- The pipeline assumes a single writer for the current processing workflow.
- Silver writes across multiple governance and data tables are not one atomic transaction.
- A failure during processing can leave partial updates that require inspection before retrying.
- Lineage currently records the Bronze version observed during processing, rather than a complete event-level history of every source change.
- The catalogue covers configured tables only.
- The deletion demonstration does not establish complete deletion across backups or external copies.

## 8. Implementation references

| Component | Main implementation |
|---|---|
| Quality log and lineage | `src/lakehouse/transformations/silver.py` |
| Processed-batch registry | `src/lakehouse/transformations/silver.py` |
| Catalogue generation | `scripts/generate_catalog.py` |
| RGPD deletion demonstration | `scripts/demo_rgpd_deletion.py` |