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

## Data source

NYC Open Data — License Applications

https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

The initial pipeline uses four successive weekly snapshots.

The historical archive and older snapshots are retained for investigation and are not part of the initial ingestion scope.

See `datasets/SOURCES.md` for source references, local artifact inventory, file sizes, row counts and SHA-256 hashes.

## Project status

- Repository foundation: completed.
- Python environment: completed.
- SeaweedFS object storage: completed.
- Bronze ingestion: implemented and verified.
- Simulated schema evolution: implemented and verified.
- Silver, Gold, analytics and governance: pending.

## Academic context

Data Engineering — I3

University of Sfax

Academic year 2026–2027