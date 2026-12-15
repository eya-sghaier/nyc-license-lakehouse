# Local Data Lakehouse — NYC License Applications

## 1. Project overview

This project implements a local Data Lakehouse using open data from the New York City Department of Consumer and Worker Protection (DCWP).

The objective is to build a complete data pipeline covering batch ingestion, transactional storage, data quality, incremental transformations, governance and analytical SQL queries.

The project uses four successive weekly snapshots of the NYC License Applications dataset. The resulting data is organized into Bronze, Silver and Gold layers, with Delta Lake providing transactional table management and DuckDB supporting analytical queries.

## 2. Architecture

```text
NYC Open Data
      |
      v
Landing Zone
      |
      v
Bronze — Raw Delta Tables
      |
      v
Silver — Cleaned and Validated Data
      |
      v
Gold — Business-Oriented Aggregations
      |
      v
DuckDB Analytics
      |
      v
CSV Results and Visualizations
```

**Main components:**

- **SeaweedFS:** local S3-compatible object storage.
- **Delta Lake:** transactional tables, schema evolution, MERGE operations, time travel and table history.
- **Python:** ingestion, transformations, governance and demonstration scripts.
- **DuckDB:** analytical SQL queries on the Gold layer.
- **PyArrow:** columnar data representation and schema management.
- **Docker Compose:** local deployment of SeaweedFS.

The pipeline is designed to run locally without a cloud account or a distributed Spark cluster.

## 3. Technology stack

| Component             | Technology                | Version            |
| --------------------- | ------------------------- | ------------------ |
| Programming language  | Python                    | 3.11–3.13          |
| Object storage        | SeaweedFS                 | 4.48               |
| Transactional storage | Delta Lake (`deltalake`)  | 1.6.6              |
| Analytical SQL        | DuckDB                    | 2.0.0              |
| Columnar processing   | PyArrow                   | 26.0.1             |
| Containerization      | Docker and Docker Compose | Local installation |
| Version control       | Git                       | Local installation |

The implementation and validation were performed using Python 3.12.7.

## 4. Data pipeline

### 4.1 Bronze layer

The Bronze layer stores the ingested source records in Delta format.

- Four real weekly snapshots ingested.
- 263,535 records from the original source files.
- 38 columns after the initial ingestion.
- Partitioning by `_batch_id`.
- Technical metadata: `_source_file`, `_ingested_at` and `_batch_id`.
- Schema evolution demonstrated by adding one synthetic column and two synthetic records.

**Current Bronze state after the schema evolution demonstration:**

| Property                        |   Value |
| ------------------------------- | ------: |
| Delta version                   |       6 |
| Total records                   | 263,537 |
| Columns                         |      39 |
| Real source records             | 263,535 |
| Synthetic demonstration records |       2 |

The two synthetic records are used exclusively to demonstrate schema evolution. They are not included in the production Silver or Gold business data.

See:

- `docs/data/bronze_schema.md`
- `docs/demonstrations/schema_evolution.md`
- `datasets/SOURCES.md`

### 4.2 Silver layer

The Silver layer contains cleaned and validated application records.

Implemented features:

- Composite technical key: `application_id` + `business_unique_id`.
- Incremental processing using Delta MERGE.
- Seven data quality rules.
- Derived columns and normalized business fields.
- Business category reference dimension.
- Quality log.
- Processed-batch registry.
- Bronze-to-Silver lineage log.
- Quarantine handling for rejected records.

**Current verified state:**

| Property                 |  Value |
| ------------------------ | -----: |
| Delta version            |      3 |
| Records                  | 68,885 |
| Columns                  |     51 |
| Business categories      |     48 |
| Processed source batches |      4 |
| Quality log entries      |     28 |
| Lineage records          |      4 |
| Rejected records         |      0 |

No records were rejected in the four real batches, so no quarantine Delta table was created.

See:

- `docs/decisions/silver_quality_rules.md`
- `docs/data/bronze_schema.md`

### 4.3 Gold layer

The Gold layer contains business-oriented aggregate tables. It is the only layer used for the project's analytical SQL scenarios.

Four Delta tables have been implemented:

| Table                      | Records | Delta version |
| -------------------------- | ------: | ------------: |
| `applications_monthly`     |     447 |             8 |
| `applications_by_category` |     848 |             7 |
| `applications_by_borough`  |     374 |             7 |
| `processing_time`          |   1,059 |             3 |

Gold transformations use partition-level overwrites based on `submission_year`.

The four tables were validated against Silver. Application totals match by year, aggregate keys are unique, and processing-time aggregates contain only valid completed records.

### 4.4 Analytics

DuckDB is used to query the Gold tables and generate CSV results and visualizations.

Eight scenarios cover the following topics:

1. Monthly application trends.
2. New applications versus renewals.
3. Most common business categories.
4. Geographic distribution across boroughs.
5. Application statuses by license type.
6. Processing time by business category.
7. Schema evolution and its impact.
8. Record correction using MERGE and time travel.

The first six scenarios address business questions. The final two demonstrate Lakehouse functionality.

Generated analytical results are stored locally under `outputs/analysis/` and `outputs/visualizations/`.

## 5. Governance and Lakehouse demonstrations

### 5.1 Governance

The implementation includes:

- A quality log recording the results of the seven Silver quality rules.
- A processed-batch registry to prevent reprocessing.
- A lineage log recording Bronze and Silver Delta versions.
- An automatically generated Delta table catalogue.

The catalogue was generated and read back successfully. It currently contains metadata for 10 existing Delta tables, including their layer, path, Delta version, row count and column count.

The quarantine table is not included because no rejected records were produced.

### 5.2 Lakehouse demonstrations

The following demonstrations have been executed and validated:

| Demonstration                  | Verified functionality                                                           |
| ------------------------------ | -------------------------------------------------------------------------------- |
| Schema evolution               | Adding a new column while preserving existing records                            |
| Correction using MERGE         | Updating a record and retaining its previous version                             |
| Transaction history            | Inspecting Delta WRITE and MERGE operations                                      |
| CHECK constraint and atomicity | Rejecting invalid data without partially committing the write                    |
| RGPD deletion                  | Deleting a synthetic subject across Bronze, Silver and Gold, then testing VACUUM |
| Optimization                   | Compacting files and applying Z-order while preserving records                   |

These demonstrations use isolated or synthetic data where appropriate, so they do not contaminate the production business tables.

See the corresponding scripts under `scripts/` and the detailed demonstration documentation as it is added under `docs/demonstrations/`.

## 6. Repository structure

```text
Project/
├── datasets/
│   ├── SOURCES.md
│   └── source investigation scripts
├── data/
│   ├── landing/
│   └── quarantine/
├── docs/
│   ├── CONTRIBUTIONS.md
│   ├── architecture.md
│   ├── data/
│   ├── decisions/
│   ├── analysis/
│   ├── demonstrations/
│   ├── governance/
│   └── deliverables/
├── outputs/
│   ├── analysis/
│   └── visualizations/
├── scripts/
├── src/
│   └── lakehouse/
│       ├── analytics/
│       ├── governance/
│       ├── ingestion/
│       └── transformations/
├── tests/
├── .env.example
├── compose.yaml
├── pyproject.toml
├── requirements.txt
├── README.md
├── PROGRESS.md
├── ROADMAP.md
└── TECHNICAL_DECISIONS.md
```

Runtime data, credentials and raw source datasets are excluded from Git.

## 7. Getting started

### 7.1 Prerequisites

Install the following:

- Python 3.11, 3.12 or 3.13.
- Git.
- Docker Desktop on Windows, or Docker Engine and Docker Compose on Linux.
- Docker Compose on macOS through Docker Desktop.

Check the installations:

```bash
python --version
git --version
docker --version
docker compose version
```

On some Linux and macOS installations, use `python3` instead of `python`.

### 7.2 Clone the repository

```bash
git clone https://github.com/eya-sghaier/nyc-license-lakehouse.git
cd nyc-license-lakehouse
```

Replace the placeholders with the repository URL and folder name.

If the project is already available locally, open a terminal in its root directory instead.

### 7.3 Create and activate the Python environment

**Windows — PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents script activation, run the following command in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

**Linux and macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Verify the active Python version:

```bash
python --version
```

### 7.4 Install dependencies

With the virtual environment activated, run:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The pinned dependencies are also listed in `requirements.txt`.

For an installation directly from the pinned requirements file:

```bash
python -m pip install -r requirements.txt
```

### 7.5 Configure object storage

Create the local environment file from the example.

**Windows — PowerShell**

```powershell
Copy-Item .env.example .env
```

**Linux and macOS**

```bash
cp .env.example .env
```

Review `.env` and configure the local SeaweedFS credentials and endpoint.

The default local configuration uses:

| Setting     | Value                         |
| ----------- | ----------------------------- |
| S3 endpoint | `http://localhost:8333`       |
| Bucket      | `lakehouse`                   |
| Region      | `us-east-1`                   |
| HTTP access | Enabled for local development |

Do not commit `.env` or share its credentials.

Start SeaweedFS:

```bash
docker compose up -d
```

Check the container status:

```bash
docker compose ps
```

The local object storage must be running before executing the ingestion and transformation scripts.

### 7.6 Prepare the source datasets

Download the four versioned CSV snapshots listed in `datasets/SOURCES.md`.

Place the files directly in the `datasets/` directory:

```text
datasets/
├── ptev-4hud_version_999.csv
├── ptev-4hud_version_1000.csv
├── ptev-4hud_version_1001.csv
└── ptev-4hud_version_1002.csv
```

The source files are not included in Git.

Check `datasets/SOURCES.md` for the source references, expected row counts and SHA-256 hashes.

### 7.7 Run Bronze ingestion

From the repository root, with the virtual environment activated, run:

```bash
python -c "from pathlib import Path; from lakehouse.ingestion.bronze_writer import write_bronze_batch; batches = [('ptev-4hud_version_999.csv', 'batch_999'), ('ptev-4hud_version_1000.csv', 'batch_1000'), ('ptev-4hud_version_1001.csv', 'batch_1001'), ('ptev-4hud_version_1002.csv', 'batch_1002')]; [print(write_bronze_batch(Path('datasets') / filename, batch_id)) for filename, batch_id in batches]"
```

Each batch ID can only be ingested once. The ingestion writer refuses to ingest an existing batch ID again.

Bronze Delta table:

```text
s3://lakehouse/bronze/license_applications
```

Partition column: `_batch_id`.

**Important:** the schema evolution demonstration is a separate, one-time operation. It appends synthetic data to Bronze and must not be rerun against an already modified table.

See `docs/demonstrations/schema_evolution.md` before executing it.

### 7.8 Run Silver transformations

After Bronze ingestion:

```bash
python scripts/run_silver.py
```

The pipeline:

1. Identifies unprocessed Bronze batches.
2. Applies the seven data quality rules.
3. Writes accepted records to Silver.
4. Sends rejected records to quarantine when applicable.
5. Updates the business category dimension.
6. Records quality results, processed batches and lineage information.

Already processed batches are skipped using the processed-batch registry.

Silver Delta table:

```text
s3://lakehouse/silver/license_applications
```

### 7.9 Build and validate Gold

After Silver processing, build the Gold tables:

```bash
python scripts/build_gold.py
```

Validate the resulting aggregates against Silver:

```bash
python scripts/validate_gold.py
```

A successful validation checks yearly record totals, aggregate key uniqueness and processing-time records.

### 7.10 Run analytical scenarios

Execute the six business analysis scenarios:

```bash
python scripts/run_analysis.py
```

Generate the visualizations:

```bash
python scripts/plot_analysis.py
```

The generated files are stored in:

```text
outputs/
├── analysis/
└── visualizations/
```

The two Lakehouse feature scenarios—schema evolution and correction using MERGE—are demonstrated separately through their scripts under `scripts/`.

### 7.11 Generate the table catalogue

After the pipeline tables have been created:

```bash
python scripts/generate_catalog.py
```

The script discovers existing Delta tables and writes their metadata to:

```text
s3://lakehouse/governance/table_catalog
```

It does not create an empty quarantine table when no rejected records exist.

## 8. Data source

**NYC Open Data — License Applications**

Dataset ID: `ptev-4hud`

Source:

[https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud](https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud)

The project uses four successive weekly snapshots:

- Version 999 — 13 November 2026.
- Version 1000 — 20 November 2026.
- Version 1001 — 27 November 2026.
- Version 1002 — 4 December 2026.

See `datasets/SOURCES.md` for the source references, local artifact inventory, row counts and SHA-256 hashes.

### Data interpretation limitations

The source files are weekly snapshots, not a history of individual application events.

Consequently:

- Differences between snapshots do not directly represent weekly application arrivals.
- A record missing from a later snapshot cannot automatically be interpreted as a deleted application.
- Application status represents the status in the observed snapshot, not a complete status-transition history.
- A renewal is represented by a new application.
- Missing borough values are retained as unspecified rather than assigned to a borough.
- Processing-time calculations use records with valid submission and closing dates.

These limitations are considered when interpreting the analytical results.

## 9. Documentation

The following documents describe the implementation and its decisions.

| Document                                  | Purpose                                            |
| ----------------------------------------- | -------------------------------------------------- |
| `README.md`                               | Project overview and execution instructions        |
| `datasets/SOURCES.md`                     | Source dataset inventory and integrity information |
| `docs/CONTRIBUTIONS.md`                   | Team contributions                                 |
| `docs/data/bronze_schema.md`              | Bronze schema and technical metadata               |
| `docs/decisions/silver_quality_rules.md`  | Silver quality rules and handling decisions        |
| `docs/demonstrations/schema_evolution.md` | Schema evolution demonstration                     |
| `TECHNICAL_DECISIONS.md`                  | Architecture and implementation decisions          |
| `PROGRESS.md`                             | Implementation progress                            |
| `ROADMAP.md`                              | Project phases and remaining work                  |

Additional documentation to be completed:

- `docs/architecture.md` — detailed architecture and data flow.
- `docs/analysis/scenarios.md` — eight scenarios, SQL queries, results, interpretations and limitations.
- `docs/demonstrations/correction_merge.md` — correction, MERGE, audit and time travel.
- `docs/demonstrations/transaction_history.md` — Delta transaction history.
- `docs/demonstrations/check_atomicity.md` — CHECK constraint and atomicity.
- `docs/demonstrations/rgpd_deletion.md` — deletion registry, logical deletion and VACUUM.
- `docs/demonstrations/optimization.md` — file compaction and Z-order.
- `docs/governance/README.md` — quality logs, lineage and table catalogue.
- `docs/installation.md` — detailed installation guide for the final deliverables.

## 10. Project status

| Component                                    | Status                                                    |
| -------------------------------------------- | --------------------------------------------------------- |
| Repository foundation and Python environment | Complete                                                  |
| SeaweedFS object storage                     | Implemented and verified                                  |
| Bronze ingestion                             | Implemented and verified                                  |
| Schema evolution                             | Demonstrated and verified                                 |
| Silver transformations                       | Implemented and verified                                  |
| Silver quality rules                         | Implemented and verified                                  |
| Quarantine handling                          | Implemented; no rejected records in the four real batches |
| Processed-batch registry                     | Implemented and verified                                  |
| Silver lineage log                           | Implemented; four records verified                        |
| Gold transformations                         | Implemented and validated                                 |
| Six business analysis scenarios              | Executed                                                  |
| Analysis visualizations                      | Generated                                                 |
| Correction using MERGE and time travel       | Demonstrated and verified                                 |
| Delta transaction history                    | Inspected and verified                                    |
| CHECK constraint and atomicity               | Demonstrated and verified                                 |
| RGPD deletion and VACUUM                     | Demonstrated and verified                                 |
| Compaction and Z-order                       | Demonstrated and verified                                 |
| Automatic table catalogue                    | Generated and read-back verified                          |
| Detailed scenario documentation              | To be completed                                           |
| Detailed demonstration documentation         | To be completed                                           |
| Installation guide                           | To be completed                                           |
| Final presentation                           | To be completed                                           |
| Demonstration video                          | To be completed                                           |

## 11. Academic context

**Data Engineering — I3**

University of Sfax

Academic year 2026–2027
