# Project Roadmap

This roadmap describes the development path followed to design, implement, and validate the local NYC License Applications Data Lakehouse.

The project follows a layered architecture, progressing from source-data investigation to ingestion, transformation, analytics, and governance.

## Phase 1 — Dataset Investigation

**Status: Completed**

Understand the source data before designing the pipeline.

- Select the NYC License Applications dataset.
- Inspect the source structure, schema, and data dictionary.
- Compare successive snapshots and identify changes.
- Investigate duplicates, missing values, and data-quality issues.
- Define the scope and limitations of the dataset.

**Outcome:** A documented understanding of the source data and the decisions required for reliable processing.

## Phase 2 — Environment and Infrastructure Setup

**Status: Completed**

Establish a reproducible local development environment.

- Organize the project repository and source-code structure.
- Configure the Python environment and dependencies.
- Deploy SeaweedFS as local S3-compatible object storage.
- Configure persistent storage and Delta Lake connectivity.
- Verify that the infrastructure supports transactional table operations.

**Outcome:** A functional local environment ready to host the Lakehouse.

## Phase 3 — Bronze: Data Ingestion

**Status: Completed**

Build the raw-data ingestion layer.

- Define the initial source schema and type conventions.
- Implement CSV reading and schema handling.
- Ingest successive source snapshots as separate batches.
- Store raw records in partitioned Delta tables.
- Attach technical metadata for traceability.
- Demonstrate schema evolution and preserve compatibility with existing records.

**Outcome:** A historical collection of ingested source observations stored in the Bronze layer.

## Phase 4 — Silver: Data Cleaning and Transformation

**Status: Completed**

Transform raw observations into reliable, structured application records.

- Define a composite business key and technical record identifier.
- Normalize and validate source fields.
- Implement data-quality rules and quarantine handling.
- Derive additional analytical attributes.
- Manage incremental processing and record corrections using MERGE.
- Maintain reference dimensions, quality logs, and lineage information.

**Outcome:** A validated Silver layer with controlled incremental updates and traceable processing.

## Phase 5 — Gold: Business-Oriented Data Modeling

**Status: Completed**

Prepare the cleaned data for analytical consumption.

- Identify the main business dimensions and measures.
- Design aggregate tables for monthly trends, categories, boroughs, and processing time.
- Implement transformations using DuckDB SQL.
- Support partition-level updates.
- Reconcile Gold aggregates with Silver data.

**Outcome:** A set of validated Gold tables ready for analytical queries.

## Phase 6 — Analytical Scenarios

**Status: Completed**

Use the Gold layer to answer questions about NYC license applications.

- Analyze monthly application trends.
- Compare new applications and renewals.
- Identify the most common business categories.
- Examine geographic distribution.
- Analyze application statuses by license type.
- Investigate application processing times.
- Explore schema evolution and record correction through dedicated Lakehouse scenarios.
- Export query results and generate visualizations.

**Outcome:** Eight documented scenarios combining business analysis with demonstrations of Lakehouse capabilities.

## Phase 7 — Lakehouse Capabilities and Demonstrations

**Status: Completed**

Verify the transactional and operational capabilities provided by Delta Lake.

- Schema evolution.
- Record correction using MERGE, audit information, and time travel.
- Historical transaction inspection.
- CHECK constraints and write atomicity.
- Logical deletion, deletion registry, and VACUUM behavior.
- File compaction and Z-order optimization.

Demonstrations use isolated synthetic data where necessary to protect the main business dataset.

**Outcome:** Verified demonstrations of the required Lakehouse functionalities.

## Phase 8 — Governance and Traceability

**Status: Completed**

Provide visibility into the data lifecycle and processing operations.

- Maintain data-quality results.
- Track processed ingestion batches.
- Record source-to-target lineage and Delta versions.
- Maintain deletion records for the relevant demonstration.
- Generate a catalogue of existing Delta tables and their metadata.

**Outcome:** A documented governance layer supporting data quality, traceability, and metadata inspection.

## Phase 9 — Final Technical Validation

**Status: Completed**

Verify that the different components work together as an integrated Lakehouse.

- Check ingestion and transformation results.
- Verify Silver data integrity and uniqueness.
- Reconcile Gold aggregates with Silver.
- Review analytical results and their interpretations.
- Verify the required Lakehouse demonstrations.
- Inspect governance records and the generated catalogue.
- Review repository organization and reproducibility instructions.

**Outcome:** A completed and technically validated local Data Lakehouse implementation.

---

## Final Project State

**All development phases have been completed.**

The resulting architecture provides an end-to-end local data pipeline:

`NYC Open Data → Bronze → Silver → Gold → DuckDB Analytics`

SeaweedFS provides local object storage, Delta Lake manages transactional tables, and the governance components provide processing traceability and metadata visibility.