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

## Assignment completeness checklist

The following requirements are based on the official project statement.
M = Mandatory assignment requirement.
D = Project decision or implementation choice.

### Context and business questions

- [M] Define a real business context and justify the need for a Lakehouse.
- [M] Formulate a problem statement using the assignment model:
  "How can [organisation] make decisions or act using [data]
  in a reliable, historical and auditable way?"
- [M] Define 3–5 principal business questions.

Working problem statement (to validate):
How can the NYC Department of Consumer and Worker Protection
use licence application data to monitor application activity,
outcomes and processing patterns in a reliable and auditable way?

Candidate business questions:
1. How does application volume evolve over time?
2. Which licence categories receive the most applications?
3. How do application outcomes vary by category and period?
4. How long does application processing take?
5. How do new applications and renewals differ?

### Data and ingestion

- [M] Use at least three successive real data batches.
- [M] Record actual volumes for every batch.
- [M] Include a schema change between two batches, real or simulated
  and explicitly identified.
- [M] Document the data source, publisher, URL, licence, period
  and data dictionary.
- [M] Preserve source files in the Landing Zone.
- [M] Bronze must be partitioned by batch.
- [M] Add _source_file, _ingested_at and _batch_id.
- [M] Normalise column names and data types.
- [M] Accept new columns through schema evolution.

### Silver

- [M] Define a technical identifier.
- [M] Implement deduplication.
- [M] Implement at least five data quality rules.
- [M] Send invalid records to quarantine.
- [M] Add derived columns.
- [M] Implement a reference dimension.
- [M] Process only new batches incrementally, using APPEND or MERGE.

### Gold

- [M] Create at least three business-oriented aggregate tables.
- [M] Recalculate affected partitions individually.
- [M] Use overwrite writes with predicates for partition recalculation.

### Analytical scenarios

- [M] Complete 6–8 analytical scenarios.
- [M] Each scenario must include:
  - Business question.
  - SQL query.
  - Result as CSV or chart.
  - Interpretation of 3–5 sentences.
  - Limitations of the analysis.
- [M] At least two scenarios must demonstrate a Lakehouse feature.
- [M] Final business analysis must query Gold.

### Six mandatory Lakehouse demonstrations

1. Schema evolution: show a new Bronze column and explain NULL
   or 0 for previous batches.
2. MERGE and audit: process corrections through Bronze and Silver,
   then compare an indicator before and after using time travel.
3. RGPD deletion: delete records across all layers, demonstrate
   historical retention, perform physical cleanup with VACUUM,
   and maintain a deletion registry.
4. CHECK and ACID: reject an invalid write and demonstrate
   that no partial write occurred.
5. Transaction history: display versions, operations and metrics.
6. Optimisation: compact small files, apply Z-order and measure
   file count or query performance.

### Governance

- [M] Quality journal.
- [M] Lineage journal showing source and target table versions.
- [M] Automatically generated table catalogue.
- [M] Deletion registry for the RGPD demonstration.

### Deliverables

- [M] Installation document: PDF, 4–8 pages.
- [M] Installation instructions with exact versions and prerequisites.
- [M] Copyable Windows and Linux/macOS commands.
- [M] Presentation: 15–20 slides.
- [M] Presentation Part A: context, problem, architecture,
  technical choices, limitations and risks.
- [M] Presentation Part B: sources, pipeline, quality results,
  analytical scenarios and six demonstrations.
- [M] Presentation annexes: generated catalogue, contribution matrix
  and declaration of AI usage.
- [M] Demonstration video: maximum five minutes.
- [M] Video must follow the seven timed shots specified in the brief.
- [M] Code and README.md.
- [M] Private Git repository shared with the teacher.
- [M] Reproducible installation that another pair can follow
  without assistance.

### Project implementation decisions

- [D] Use four recent weekly snapshots as the initial real batches.
- [D] Keep the historical archive outside the first implementation
  until the recent-snapshot pipeline works.
- [D] Use a controlled, documented schema evolution simulation
  if the real snapshots do not provide a suitable change.
- [D] Use a local CPU-based architecture with no Spark or Java.
- [D] Keep personal contact details out of analytical outputs
  unless they are genuinely necessary.
- [D] Do not claim legal RGPD compliance solely from the demonstration.

### Deadline

Official submission deadline: 15 December 2026.
