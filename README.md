# Local Data Lakehouse — NYC License Applications

## Project overview

This academic project implements a local Data Lakehouse using open data from the NYC Department of Consumer and Worker Protection (DCWP).

It explores batch ingestion, Delta Lake storage, data quality, incremental transformations, governance and SQL analytics.

## Architecture

```text
Open Data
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
Gold — Business-oriented Aggregations
    |
    v
DuckDB Analytics
    |
    v
CSV Exports, Visualizations and Insights
```

SeaweedFS provides local S3-compatible object storage.

Delta Lake provides transactional table management.

Python orchestrates the pipeline.

DuckDB performs analytical SQL queries.

## Technology stack

- Python 3.11–3.13
- SeaweedFS 4.48
- deltalake 1.6.6
- DuckDB 2.0.0
- PyArrow 26.0.1
- Docker and Docker Compose
- Git

## Current implementation

### Bronze

- Four real weekly snapshots ingested.
- 263,535 real source records.
- 38 columns after real ingestion.
- Delta version 6 after the schema evolution demonstration.
- 263,537 total rows, including two synthetic demonstration records.
- Partitioned by `_batch_id`.

### Silver

- 68,885 current records.
- 51 columns.
- Composite key: `application_id` + `business_unique_id`.
- Incremental processing using Delta MERGE.
- Seven data quality rules.
- Quarantine, quality log and processed-batch registry.
- Reference dimension containing 48 business categories.
- Separate lineage log with four verified historical records.

The four real source batches produced no quarantined records.

## Repository structure

- `datasets/`: source investigation scripts and local source files
- `data/`: local runtime data, excluded from Git
- `src/`: Lakehouse implementation
- `scripts/`: execution utilities
- `tests/`: automated tests
- `docs/`: technical documentation
- `outputs/`: generated analytical results

## Getting started

### 1. Prepare the Python environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

### 2. Configure local object storage

Copy `.env.example` to `.env` and configure your local credentials.

Start SeaweedFS:

```bash
docker compose up -d
```

The local S3 endpoint is:

`http://localhost:8333`

The configured bucket is `lakehouse`.

### 3. Prepare source data

Obtain the four versioned source CSV files listed in `datasets/SOURCES.md` and place them in the `datasets/` directory.

The required files are:

- `ptev-4hud_version_999.csv`
- `ptev-4hud_version_1000.csv`
- `ptev-4hud_version_1001.csv`
- `ptev-4hud_version_1002.csv`

Raw source files are excluded from Git.

### 4. Run Bronze ingestion

From the repository root, with the virtual environment activated, execute:

```python
from pathlib import Path

from lakehouse.ingestion.bronze_writer import write_bronze_batch

batches = [
    ("ptev-4hud_version_999.csv", "batch_999"),
    ("ptev-4hud_version_1000.csv", "batch_1000"),
    ("ptev-4hud_version_1001.csv", "batch_1001"),
    ("ptev-4hud_version_1002.csv", "batch_1002"),
]

for filename, batch_id in batches:
    result = write_bronze_batch(
        Path("datasets") / filename,
        batch_id,
    )
    print(result)
```

Each batch ID can only be ingested once. The writer refuses accidental re-ingestion of an existing batch.

Bronze Delta table:

`s3://lakehouse/bronze/license_applications`

Partition column: `_batch_id`.

A separate demonstration script simulates schema evolution by
adding a synthetic column and two synthetic records.
These records are excluded from normal business processing.
See `docs/demonstrations/schema_evolution.md`.

The schema evolution demonstration is a one-time operation against the
initial Bronze state. Do not rerun it against an already modified table.

### 5. Run Silver transformations

After Bronze ingestion, execute:

```powershell
python scripts/run_silver.py
```
The pipeline:
- Processes unprocessed Bronze batches.
- Applies the seven data quality rules.
- Writes accepted records to the Silver Delta table.
- Sends rejected records to quarantine.
- Updates the reference dimension and quality log.
- Records processed batches and lineage information.
Already processed batches are skipped using the processed-batch registry.

Silver Delta table:

s3://lakehouse/silver/license_applications

The four existing lineage records were backfilled and verified against Delta transaction history. Automatic lineage recording for newly processed batches is implemented but has not yet been verified end-to-end.

## Data source

NYC Open Data — License Applications

https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

The initial pipeline uses four successive weekly snapshots.

See `datasets/SOURCES.md` for source references, local artifact inventory, file sizes, row counts and SHA-256 hashes.

## Project status

| Component | Status |
|---|---|
| Repository foundation | Complete |
| Python environment | Complete |
| SeaweedFS object storage | Implemented and verified |
| Bronze ingestion | Implemented and verified |
| Schema evolution demonstration | Implemented and verified |
| Silver transformations | Implemented and verified |
| Silver quality and quarantine | Implemented and verified |
| Silver lineage log | Implemented; four records verified |
| Gold transformations | Pending |
| Analytical scenarios | Pending |
| Remaining lakehouse demonstrations | Pending |
| Table catalogue | Pending |
| Installation guide | Pending |
| Presentation and demonstration video | Pending |

The project is an ongoing academic implementation.

## Academic context

Data Engineering — I3

University of Sfax

Academic year 2026–2027