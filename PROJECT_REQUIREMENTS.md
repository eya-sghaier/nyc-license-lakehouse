# Project Requirements

## 1. Project objective

Implement a reproducible local Data Lakehouse using open data.

The implementation must follow:

Landing -> Bronze -> Silver -> Gold -> DuckDB Analytics

## 2. Required technologies

| Component | Required version |
|---|---|
| Python | 3.11–3.13 |
| SeaweedFS | 4.48 |
| Docker image | chrislusf/seaweedfs:4.48 |
| Delta Lake | deltalake==1.6.6 |
| DuckDB | 2.0.0 |
| PyArrow | 26.0.1 |

Compatibility must be verified before installation.

## 3. Architecture requirements

### Landing
- Preserve original source files.
- Keep raw sources separate from processed tables.
- Track source files and ingestion batches.

### Bronze
- Store source data in Delta format.
- Preserve source information.
- Add _source_file, _ingested_at and _batch_id.
- Support repeatable ingestion.
- Demonstrate schema evolution.

### Silver
- Clean and standardise records.
- Apply at least five meaningful data-quality rules.
- Quarantine invalid records with rejection reasons.
- Create derived analytical columns.
- Demonstrate incremental APPEND and MERGE.
- Record quality metrics and lineage.

### Gold
- Create at least three business-oriented aggregate tables.
- Recalculate only affected partitions where applicable.

### Analytics
- Use DuckDB for analytical SQL.
- Use Gold as the source for final business analysis.
- Export results to CSV and create visualisations.
- Explain the business meaning and limitations of results.

## 4. Governance

Implement:
- Data-quality journal.
- Data-lineage journal.
- Deletion registry.
- Automatically generated table catalogue.

## 5. Mandatory demonstrations

1. Schema evolution, including the treatment of older records.
2. MERGE/UPSERT, including updates, inserts and time travel.
3. Logical and physical deletion, including a deletion registry and VACUUM evidence.
4. CHECK constraint and ACID atomicity.
5. Delta transaction history.
6. File compaction and Z-order optimisation, with measurable evidence.

Retention safety must not be bypassed casually. Preserve evidence before physical deletion.

## 6. Business analysis

Develop 3–5 principal business questions and cover 6–8 analytical scenarios.

Candidate topics:
- Application volume over time.
- Application volume by business category.
- Outcomes by category and period.
- Processing times.
- New applications versus renewals.

Final questions and conclusions must be based on actual data and verified field semantics.

## 7. Reproducibility

A new user must be able to:
- Clone the repository.
- Configure the local environment.
- Prepare the source data.
- Start the required services.
- Execute the pipeline.
- Run tests and demonstrations.
- Reproduce analytical outputs.

## 8. Constraints

- Local execution.
- CPU-only environment.
- No cloud account requirement.
- No Spark or Java.
- Avoid unnecessary complexity.
- Preserve original source data.
- Document assumptions and limitations.
