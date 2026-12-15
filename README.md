# Local Data Lakehouse — NYC License Applications

## 1. Project Overview

This project implements a local Data Lakehouse using open data from the New York City Department of Consumer and Worker Protection (DCWP).

The objective is to build an end-to-end data pipeline covering batch ingestion, transactional storage, data quality, incremental transformations, governance, and analytical SQL queries.

The project uses four successive weekly snapshots of the NYC License Applications dataset. Data is organized into Bronze, Silver, and Gold layers, with Delta Lake providing transactional table management and DuckDB supporting analytical queries.

The solution runs locally using open-source technologies, without requiring a cloud account or a distributed Spark cluster.

## 2. Architecture

```text
NYC Open Data
     |
     v
Versioned CSV Snapshots
     |
     v
datasets/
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

- **SeaweedFS:** Local S3-compatible object storage.
- **Delta Lake:** Transactional tables, schema evolution, MERGE operations, time travel, and transaction history.
- **Python:** Ingestion, transformations, governance, and demonstration scripts.
- **DuckDB:** Analytical SQL queries on the Gold layer.
- **PyArrow:** Columnar data representation and schema management.
- **Docker Compose:** Local deployment of SeaweedFS.

## 3. Technology Stack

| Component | Technology | Version |
|---|---|---|
| Programming language | Python | 3.11–3.13 |
| Object storage | SeaweedFS | 4.48 |
| Transactional storage | Delta Lake (`deltalake`) | 1.6.6 |
| Analytical SQL | DuckDB | 2.0.0 |
| Columnar processing | PyArrow | 26.0.1 |
| Containerization | Docker and Docker Compose | Local installation |
| Version control | Git | Local installation |

Implementation and validation were performed using Python 3.12.7.

## 4. Data Pipeline

### 4.1 Bronze Layer

The Bronze layer stores ingested source records in Delta format.

Implemented features:

- Four real weekly snapshots ingested.
- 263,535 records from the original source files.
- 38 columns after initial ingestion.
- Partitioning by `_batch_id`.
- Technical metadata: `_source_file`, `_ingested_at`, and `_batch_id`.
- Schema evolution demonstrated by adding a synthetic column and two synthetic records.

**Verified Bronze state after the schema evolution demonstration:**

| Property | Value |
|---|---:|
| Delta version | 6 |
| Total records | 263,537 |
| Columns | 39 |
| Real source records | 263,535 |
| Synthetic demonstration records | 2 |

The two synthetic records are exclusively for demonstrating schema evolution. They are excluded from normal Silver processing and business analysis.

Documentation:
- `docs/data/bronze_schema.md`
- `docs/demonstrations/schema_evolution.md`
- `datasets/SOURCES.md`

### 4.2 Silver Layer

The Silver layer contains cleaned and validated application records.

Implemented features:

- Composite technical key: `application_id` + `business_unique_id`.
- Incremental processing using Delta MERGE.
- Seven data quality rules.
- Derived columns and normalized business fields.
- Business category reference dimension.
- Quarantine handling for rejected records.
- Quality log.
- Processed-batch registry.
- Bronze-to-Silver lineage log.

**Verified Silver state:**

| Property | Value |
|---|---:|
| Delta version | 3 |
| Records | 68,885 |
| Columns | 51 |
| Business categories | 48 |
| Processed source batches | 4 |
| Quality log entries | 28 |
| Lineage records | 4 |
| Rejected records | 0 |

The quality rules Q01–Q05 reject invalid records, while Q06–Q07 flag records requiring attention without rejecting them.

No records were rejected in the four real batches. Consequently, no quarantine Delta table was created.

Documentation:
- `docs/decisions/silver_quality_rules.md`
- `docs/data/bronze_schema.md`
- `docs/governance.md`

### 4.3 Gold Layer

The Gold layer contains business-oriented aggregate tables used by the analytical scenarios.

Four Delta tables have been implemented:

| Table | Aggregate records |
|---|---:|
| `applications_monthly` | 447 |
| `applications_by_category` | 848 |
| `applications_by_borough` | 374 |
| `processing_time` | 1,059 |

Gold transformations use partition-level overwrites based on `submission_year`.

Validation against Silver confirmed:

- Monthly, category, and borough aggregates reconcile with Silver application totals by year.
- Aggregate keys are unique.
- Processing-time aggregates contain only valid completed records.
- The processing-time source records reconcile with the valid Silver processing records.

### 4.4 Analytics

DuckDB is used to query Gold tables and generate CSV results and visualizations.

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

The six business-analysis scenarios are executed through `scripts/run_analysis.py`. Schema evolution and correction using MERGE are demonstrated separately.

Generated analytical results are stored locally under `outputs/analysis/` and `outputs/visualizations/`.

## 5. Governance and Lakehouse Demonstrations

### 5.1 Governance

The implementation includes:

- A quality log recording the results of the seven Silver quality rules.
- A processed-batch registry to prevent reprocessing.
- A lineage log recording source and target Delta versions.
- A generated Delta table catalogue containing metadata for the configured table inventory.

The catalogue was generated and read back successfully. It contains metadata for 10 existing Delta tables, including their layer, path, Delta version, row count, and column count.

The quarantine table is not included because no rejected records were produced.

See `docs/governance.md`.

### 5.2 Lakehouse Demonstrations

The following demonstrations have been executed and validated:

| Demonstration | Verified functionality |
|---|---|
| Schema evolution | Adding a new column while preserving existing records |
| Correction using MERGE | Updating a record while retaining its previous version |
| Transaction history | Inspecting Delta WRITE and MERGE operations |
| CHECK constraint and atomicity | Rejecting invalid data without partially committing the write |
| RGPD deletion | Deleting a synthetic subject across Bronze, Silver, and Gold, then testing VACUUM |
| Optimization | Compacting files and applying Z-order while preserving records |

These demonstrations use isolated or synthetic data where appropriate, avoiding contamination of the production business tables.

The RGPD demonstration validates deletion and historical file removal within isolated Delta tables. It does not establish full GDPR compliance across backups, external copies, or other storage systems.

The optimization demonstration measures file-count reduction and record preservation; it does not claim a measured query-speed improvement.

Detailed documentation and scripts are available under:
- `docs/demonstrations/`
- `scripts/`

## 6. Repository Structure

```text
nyc-license-lakehouse/
├── datasets/
│   └── SOURCES.md
├── docs/
│   ├── analysis/
│   │   └── scenarios.md
│   ├── data/
│   │   └── bronze_schema.md
│   ├── decisions/
│   │   └── silver_quality_rules.md
│   ├── demonstrations/
│   │   ├── check_constraint_atomicity.md
│   │   ├── correction_merge.md
│   │   ├── optimization.md
│   │   ├── rgpd_deletion.md
│   │   ├── schema_evolution.md
│   │   └── transaction_history.md
│   ├── CONTRIBUTIONS.md
│   ├── governance.md
│   └── INSTALLATION.md
├── scripts/
│   ├── build_gold.py
│   ├── demo_check_atomicity.py
│   ├── demo_correction_merge.py
│   ├── demo_optimization.py
│   ├── demo_rgpd_deletion.py
│   ├── generate_catalog.py
│   ├── plot_analysis.py
│   ├── run_analysis.py
│   └── validate_gold.py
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

Runtime data, credentials, raw source datasets, and generated outputs are excluded from Git.

## 7. Getting Started

For the complete installation procedure, see [`docs/INSTALLATION.md`](docs/INSTALLATION.md).

### 7.1 Prerequisites

Install:

- Python 3.11, 3.12, or 3.13.
- Git.
- Docker Desktop on Windows or macOS.
- Docker Engine and Docker Compose on Linux.

Check the installations:

```bash
python --version
git --version
docker --version
docker compose version
```

On some Linux and macOS installations, use `python3` instead of `python`.

### 7.2 Clone the Repository

```bash
git clone https://github.com/eya-sghaier/nyc-license-lakehouse.git
cd nyc-license-lakehouse
```

If the project is already available locally, open a terminal in its root directory instead.

### 7.3 Create and Activate the Python Environment

**Windows — PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents script activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

**Linux and macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Verify:

```bash
python --version
```

### 7.4 Install Dependencies

With the virtual environment activated:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Pinned dependencies are listed in `requirements.txt`.

Alternatively:

```bash
python -m pip install -r requirements.txt
```

### 7.5 Configure Object Storage

Create the local environment file.

**Windows — PowerShell**

```powershell
Copy-Item .env.example .env
```

**Linux and macOS**

```bash
cp .env.example .env
```

Review `.env` and configure the local SeaweedFS credentials and endpoint.

Default configuration:

| Setting | Value |
|---|---|
| S3 endpoint | `http://localhost:8333` |
| Bucket | `lakehouse` |
| Region | `us-east-1` |
| HTTP access | Enabled for local development |

Do not commit `.env` or share its credentials.

Start SeaweedFS:

```bash
docker compose up -d
```

Check the container:

```bash
docker compose ps
```

SeaweedFS must be running before executing ingestion and transformation scripts.

### 7.6 Prepare the Source Datasets

Download the four versioned CSV snapshots listed in `datasets/SOURCES.md`.

Place them directly in `datasets/`:

```text
datasets/
├── ptev-4hud_version_999.csv
├── ptev-4hud_version_1000.csv
├── ptev-4hud_version_1001.csv
└── ptev-4hud_version_1002.csv
```

The source files are not included in Git.

Check `datasets/SOURCES.md` for source references, expected row counts, and SHA-256 hashes.

### 7.7 Run Bronze Ingestion

From the repository root:

```bash
python -c "from pathlib import Path; from lakehouse.ingestion.bronze_writer import write_bronze_batch; batches = [('ptev-4hud_version_999.csv', 'batch_999'), ('ptev-4hud_version_1000.csv', 'batch_1000'), ('ptev-4hud_version_1001.csv', 'batch_1001'), ('ptev-4hud_version_1002.csv', 'batch_1002')]; [print(write_bronze_batch(Path('datasets') / filename, batch_id)) for filename, batch_id in batches]"
```

Each batch ID can only be ingested once. The ingestion writer refuses to ingest an existing batch ID again.

Bronze Delta table:

```text
s3://lakehouse/bronze/license_applications
```

Partition column: `_batch_id`.

**Important:** The schema evolution demonstration is a separate, one-time operation. It appends synthetic data to Bronze and must not be rerun against an already modified table.

See `docs/demonstrations/schema_evolution.md` for details.

### 7.8 Run Silver Transformations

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
6. Records quality results, processed batches, and lineage information.

Already processed batches are skipped using the processed-batch registry.

Silver Delta table:

```text
s3://lakehouse/silver/license_applications
```

### 7.9 Build and Validate Gold

Build the Gold tables:

```bash
python scripts/build_gold.py
```

Validate the aggregates against Silver:

```bash
python scripts/validate_gold.py
```

Validation checks yearly record totals, aggregate key uniqueness, and processing-time records.

### 7.10 Run Analytical Scenarios

Execute the six business-analysis scenarios:

```bash
python scripts/run_analysis.py
```

Generate visualizations:

```bash
python scripts/plot_analysis.py
```

Generated files are stored locally:

```text
outputs/
├── analysis/
└── visualizations/
```

The Lakehouse feature demonstrations are executed separately through their respective scripts under `scripts/`.

### 7.11 Generate the Table Catalogue

After the pipeline tables have been created:

```bash
python scripts/generate_catalog.py
```

The script reads metadata for the configured existing Delta tables and writes the catalogue to:

```text
s3://lakehouse/governance/table_catalog
```

It does not create an empty quarantine table when no rejected records exist.

## 8. Data Source

**NYC Open Data — License Applications**

- Dataset ID: `ptev-4hud`
- Publisher: New York City Department of Consumer and Worker Protection (DCWP)
- Source: [NYC License Applications](https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud)

The project uses four successive weekly snapshots:

| Version | Snapshot date | Records |
|---|---|---:|
| 999 | 13 November 2026 | 65,887 |
| 1000 | 20 November 2026 | 65,886 |
| 1001 | 27 November 2026 | 65,885 |
| 1002 | 4 December 2026 | 65,877 |
| **Total** | | **263,535** |

See `datasets/SOURCES.md` for source references, local artifact inventory, row counts, and SHA-256 hashes.

### Data Interpretation Limitations

The source files are weekly snapshots, not a history of individual application events.

Consequently:

- Differences between snapshots do not directly represent weekly application arrivals.
- A record missing from a later snapshot cannot automatically be interpreted as a deleted application.
- Application status represents the status in the observed snapshot, not a complete status-transition history.
- A renewal is represented by a new application.
- Missing borough values are retained as unspecified rather than assigned to a borough.
- Processing-time calculations use records with valid submission and closing dates.

These limitations are considered when interpreting the analytical results.

## 9. Project Documentation

| Document | Purpose |
|---|---|
| `README.md` | Project overview and execution instructions |
| `docs/INSTALLATION.md` | Installation and setup guide |
| `datasets/SOURCES.md` | Source dataset inventory and integrity information |
| `docs/CONTRIBUTIONS.md` | Team contributions |
| `docs/data/bronze_schema.md` | Bronze schema and technical metadata |
| `docs/decisions/silver_quality_rules.md` | Silver quality rules and handling decisions |
| `docs/analysis/scenarios.md` | Business analysis scenarios |
| `docs/governance.md` | Quality logs, lineage, and catalogue |
| `docs/demonstrations/` | Detailed documentation for the six Lakehouse demonstrations |
| `TECHNICAL_DECISIONS.md` | Architecture and implementation decisions |
| `PROGRESS.md` | Implementation progress |
| `ROADMAP.md` | Project phases and organization |

## 10. Academic Context

**Data Engineering — I3**  
University of Sfax  
Academic year 2026–2027

**Project team:** Eya Sghaier and Mohamed Yassine Rekik
