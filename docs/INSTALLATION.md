# Installation and Reproduction Guide

**NYC License Applications â€” Local Data Lakehouse**

## 1. Project overview

We built a local Data Lakehouse using four historical weekly snapshots of the NYC Department of Consumer and Worker Protection (DCWP) License Applications dataset.

Our pipeline is organized into three layers:

- **Bronze:** stores the ingested source records in Delta Lake.
- **Silver:** applies data-quality rules, deduplication, transformations and incremental updates.
- **Gold:** contains business-oriented aggregates used for analytical SQL queries.

We use SeaweedFS as local S3-compatible object storage, Delta Lake for transactional table management and DuckDB for analytical queries.

The project runs locally. It does not require a cloud account or a distributed Spark cluster.

## 2. Prerequisites

We recommend the following environment, which matches our tested development setup.

| Component | Version / requirement |
|---|---|
| Operating system | Windows, Linux or macOS |
| Python | 3.11â€“3.13 |
| Python used during development | 3.12.7 |
| Docker | 28.0.4 |
| Docker Compose | v2.34.0 |
| Git | 2.48.1 |
| SeaweedFS | 4.48 |
| Delta Lake (`deltalake`) | 1.6.6 |
| DuckDB | 2.0.0 |
| PyArrow | 26.0.1 |
| python-dotenv | 1.2.4 |
| pytz | 2026.6 |
| matplotlib | 3.11.2 |
| pytest (development) | 9.2.0 |

Docker Desktop is suitable for Windows and macOS. On Linux, Docker Engine and the Docker Compose plugin can be used.

We recommend at least 8 GB of RAM, in accordance with the project constraints. Available disk space must accommodate the source CSV files, Docker image and persistent Delta data.

Check the installed tools:

**Windows PowerShell**
```powershell
python --version
docker --version
docker compose version
git --version
```

**Linux / macOS**
```bash
python3 --version
docker --version
docker compose version
git --version
```

## 3. Obtain the project and source data

### 3.1 Obtain the repository

After cloning or extracting the project, open a terminal at its root directory.

The root directory must contain:

```text
compose.yaml
pyproject.toml
requirements.txt
.env.example
scripts/
src/
datasets/
```

If using Git:

```bash
git clone https://github.com/eya-sghaier/nyc-license-lakehouse.git
cd nyc-license-lakehouse
```

The repository URL will be provided with the project submission.

### 3.2 Prepare the source snapshots

Our initial pipeline uses four preserved historical CSV snapshots:

| File | Source version date | Rows |
|---|---|---:|
| `ptev-4hud_version_999.csv` | 13 Nov 2026 | 65,887 |
| `ptev-4hud_version_1000.csv` | 20 Nov 2026 | 65,886 |
| `ptev-4hud_version_1001.csv` | 27 Nov 2026 | 65,885 |
| `ptev-4hud_version_1002.csv` | 4 Dec 2026 | 65,877 |

Place all four files directly inside:

```text
datasets/
```

The expected paths are:

```text
datasets/ptev-4hud_version_999.csv
datasets/ptev-4hud_version_1000.csv
datasets/ptev-4hud_version_1001.csv
datasets/ptev-4hud_version_1002.csv
```

The original CSV files are not committed to the Git repository.

**Important source limitation:** the current NYC OpenData export endpoint returns the dataset as it exists at download time. It does not reproduce the historical versions used in our project. The exact revision-specific download URLs were not retained. Therefore, the four preserved files must be obtained separately; a fresh current export is not an equivalent replacement.

Dataset source:

https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

For the expected file sizes, row counts and SHA-256 hashes, consult `datasets/SOURCES.md`.

Verify the files before ingestion.

**Windows PowerShell**
```powershell
Get-FileHash .\datasets\ptev-4hud_version_999.csv -Algorithm SHA256
Get-FileHash .\datasets\ptev-4hud_version_1000.csv -Algorithm SHA256
Get-FileHash .\datasets\ptev-4hud_version_1001.csv -Algorithm SHA256
Get-FileHash .\datasets\ptev-4hud_version_1002.csv -Algorithm SHA256
```

**Linux / macOS**
```bash
sha256sum datasets/ptev-4hud_version_999.csv
sha256sum datasets/ptev-4hud_version_1000.csv
sha256sum datasets/ptev-4hud_version_1001.csv
sha256sum datasets/ptev-4hud_version_1002.csv
```

Compare the resulting hashes with `datasets/SOURCES.md`.

### 3.3 Data directories

The repository contains:

- `datasets/`: source snapshots and source-investigation material.
- `data/landing/`: an existing but currently empty landing directory.
- `data/quarantine/`: a local directory reserved for quarantine-related files.

The current Bronze ingestion command reads the CSV snapshots directly from `datasets/`. It does not require copying them into `data/landing/`.

## 4. Configure Python and install dependencies

Run the following commands from the project root.

### Windows PowerShell

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, allow it for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Upgrade pip and install the project with its development dependency:

```powershell
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The project configuration reads its required dependencies from `requirements.txt`. The optional `dev` dependency installs pytest.

Verify the installation:

```bash
python -m pip show deltalake duckdb pyarrow python-dotenv pytz matplotlib pytest
```

## 5. Configure and start SeaweedFS

We use Docker Compose to start SeaweedFS 4.48 with persistent storage.

### 5.1 Create the environment file

Copy the example configuration.

**Windows PowerShell**
```powershell
Copy-Item .env.example .env
```

**Linux / macOS**
```bash
cp .env.example .env
```

The example configuration is:

```dotenv
AWS_ACCESS_KEY_ID=lakehouse_admin
AWS_SECRET_ACCESS_KEY=change-me-local-secret
AWS_REGION=us-east-1
AWS_ENDPOINT_URL=http://localhost:8333
S3_BUCKET=lakehouse
S3_ALLOW_HTTP=true
```

These settings configure the local S3-compatible endpoint used by the Python Delta Lake client.

The example credentials are for local development. Replace the example secret when using a shared or exposed environment. Do not commit `.env` to Git.

### 5.2 Start the storage service

From the directory containing `compose.yaml`:

```bash
docker compose up -d
```

Check the container:

```bash
docker compose ps
```

If the service does not start, inspect its logs:

```bash
docker compose logs --tail 50 seaweedfs
```

The S3 endpoint is configured at:

```text
http://localhost:8333
```

The Docker Compose configuration uses a persistent Docker volume named `seaweedfs_data`. This keeps the local storage data available across container restarts.

Keep SeaweedFS running while executing the ingestion, transformation and analytics scripts.

## 6. Execute the lakehouse pipeline

Run all Python commands from the repository root with the virtual environment activated.

### 6.1 Bronze ingestion

We ingest the four preserved CSV snapshots with their corresponding batch identifiers.

```powershell
python -c "from pathlib import Path; from lakehouse.ingestion.bronze_writer import write_bronze_batch; batches = [('ptev-4hud_version_999.csv', 'batch_999'), ('ptev-4hud_version_1000.csv', 'batch_1000'), ('ptev-4hud_version_1001.csv', 'batch_1001'), ('ptev-4hud_version_1002.csv', 'batch_1002')]; [print(write_bronze_batch(Path('datasets') / filename, batch_id)) for filename, batch_id in batches]"
```

The ingestion writer refuses to ingest an existing batch identifier again. Do not rerun this command against an already populated storage environment.

Bronze table:

```text
s3://lakehouse/bronze/license_applications
```

The four real snapshots contain 263,535 source records in total. The separate schema-evolution demonstration adds two synthetic records; these are not part of the real source dataset.

### 6.2 Silver transformations

After Bronze ingestion, execute:

```bash
python scripts/run_silver.py
```

The Silver pipeline applies the quality rules, creates the curated records and updates its governance tables.

Main outputs:

```text
silver/license_applications
silver/dim_business_category
governance/quality_log
governance/silver_lineage
silver/_metadata/processed_batches
```

### 6.3 Build Gold

Execute:

```bash
python scripts/build_gold.py
```

The script builds four Gold aggregate tables:

```text
gold/applications_monthly
gold/applications_by_category
gold/applications_by_borough
gold/processing_time
```

The Gold tables are partitioned by submission year.

### 6.4 Validate Gold

Run:

```bash
python scripts/validate_gold.py
```

The validation checks annual reconciliation with Silver, aggregate-key uniqueness and processing-time consistency.

The expected successful final message is:

```text
GOLD VALIDATION PASSED
```

### 6.5 Run the analytical scenarios

Execute:

```bash
python scripts/run_analysis.py
```

The six business-analysis scenarios export their results to:

```text
outputs/analysis/
```

Generate the corresponding visualizations:

```bash
python scripts/plot_analysis.py
```

The charts are saved in:

```text
outputs/visualizations/
```

### 6.6 Generate the table catalogue

Finally, execute:

```bash
python scripts/generate_catalog.py
```

The catalogue is written to:

```text
s3://lakehouse/governance/table_catalog
```

It describes the configured existing Delta tables, including their versions, row counts and column metadata.

## 7. Tests and verification

Run the automated test suite from the repository root:

```bash
python -m pytest
```

Additional inspection scripts are available:

```bash
python scripts/audit_silver_keys.py
python scripts/profile_silver_quality.py
python scripts/check_schema_compatibility.py
```

These scripts support key-integrity checks, quality profiling and schema-compatibility investigation.

The demonstration scripts are separate from the normal production pipeline. They include:

- `scripts/demo_schema_evolution.py`
- `scripts/demo_correction_merge.py`
- `scripts/demo_check_atomicity.py`
- `scripts/demo_rgpd_deletion.py`
- `scripts/demo_optimization.py`

Some demonstrations create synthetic Delta records or tables. In particular, the schema-evolution demonstration appends synthetic records to the Bronze table. Run demonstrations only in a fresh or deliberately prepared test environment, following the corresponding documentation in `docs/demonstrations/`.

## 8. Troubleshooting

| Problem | What to check |
|---|---|
| Docker service does not start | Check Docker Desktop / Docker Engine and run `docker compose logs seaweedfs`. |
| Python cannot connect to storage | Check that SeaweedFS is running and that `AWS_ENDPOINT_URL` is `http://localhost:8333`. |
| Missing environment variables | Confirm that `.env` exists at the project root and contains the required values. |
| CSV file not found | Check the four filenames and ensure they are directly inside `datasets/`. |
| Batch already exists | Do not ingest the same batch identifier again into an existing Bronze table. |
| Delta table not found | Check that the previous pipeline stage completed successfully. |
| Historical snapshot hash differs | Compare the file against the expected hash in `datasets/SOURCES.md`; do not silently replace it with the current export. |

## 9. Reproduction notes

The initial results documented in this project correspond to four preserved historical source snapshots and the local software versions listed in this guide.

The Bronze schema-evolution and other technical demonstrations use synthetic data and should be distinguished from the real business-analysis dataset.

The local object-storage configuration uses HTTP for development. It is not intended as a production security configuration.

For further details:

- Source inventory: `datasets/SOURCES.md`
- Bronze schema: `docs/data/bronze_schema.md`
- Silver quality rules: `docs/decisions/silver_quality_rules.md`
- Analytical scenarios: `docs/analysis/scenarios.md`
- Governance: `docs/governance.md`
- Demonstrations: `docs/demonstrations/`
