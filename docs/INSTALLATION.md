# Installation and Reproduction Guide

**NYC License Applications — Local Data Lakehouse**  
**I3 Data Engineering · Eya Sghaier & Mohamed Yassine Rekik**

**GitHub repository:** https://github.com/eya-sghaier/nyc-license-lakehouse

---

## 1. Project overview

This project implements a local Data Lakehouse using historical weekly snapshots of the New York City Department of Consumer and Worker Protection (DCWP) License Applications dataset.

The pipeline follows the medallion architecture:

- **Bronze:** stores ingested source records in Delta Lake, together with technical ingestion metadata.
- **Silver:** applies data-quality rules, deduplication, transformations and incremental reconciliation.
- **Gold:** contains business-oriented aggregate tables used for analytical SQL queries.

The project uses the following technologies:

| Technology | Role |
|---|---|
| SeaweedFS | Local S3-compatible object storage |
| Delta Lake (`deltalake` / delta-rs) | Transactional table storage, versioning and table operations |
| DuckDB | SQL transformations and analytical queries |
| Apache Arrow / PyArrow | Columnar data exchange |
| Python | Pipeline orchestration |
| Docker Compose | Local storage deployment |

Everything runs locally. No cloud account, Java installation or distributed Spark cluster is required.

## 2. Prerequisites

### 2.1 Software requirements

The following versions were used during development and testing.

| Component | Version |
|---|---|
| Operating system | Windows 10/11, Linux or macOS |
| Python | 3.11–3.13 |
| Python used during development | 3.12.7 |
| Docker | 28.0.4 |
| Docker Compose | v2.34.0 |
| Git | 2.48.1 |
| SeaweedFS | 4.48 |
| Delta Lake (`deltalake`) | 1.6.6 |
| DuckDB | 2.0.0 |
| Apache Arrow (`pyarrow`) | 26.0.1 |

Python dependencies are defined by the project configuration and `requirements.txt`. Install them from the repository rather than installing individual libraries manually.

Docker Desktop is suitable for Windows and macOS. On Linux, Docker Engine and the Docker Compose plugin can be used.

### 2.2 Hardware requirements

The project is designed to run on a laptop with approximately **8 GB of RAM**.

Allow sufficient free disk space for:

- The four historical CSV snapshots.
- The SeaweedFS Docker image.
- Persistent object-storage data.
- Delta table files and transaction logs.
- Generated analysis outputs.

### 2.3 Verify the installed tools

**Windows — PowerShell**

```powershell
py --version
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

Make sure Docker is running before proceeding.

## 3. Obtain the repository and source data

### 3.1 Clone the repository

Clone the public repository:

```bash
git clone https://github.com/eya-sghaier/nyc-license-lakehouse.git
cd nyc-license-lakehouse
```

Run all subsequent commands from the repository root.

### 3.2 Obtain the historical source snapshots

The source CSV files are not committed to Git. They must be downloaded separately.

**Dataset:** [NYC DCWP License Applications](https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud)

The baseline pipeline uses four historical weekly snapshots:

| Batch ID | Filename | Snapshot date | Source rows |
|---|---|---|---:|
| `batch_999` | `ptev-4hud_version_999.csv` | 13 Nov 2026 | 65,887 |
| `batch_1000` | `ptev-4hud_version_1000.csv` | 20 Nov 2026 | 65,886 |
| `batch_1001` | `ptev-4hud_version_1001.csv` | 27 Nov 2026 | 65,885 |
| `batch_1002` | `ptev-4hud_version_1002.csv` | 4 Dec 2026 | 65,877 |
| **Total** | **4 snapshots** | | **263,535** |

To obtain the historical exports:

1. Open the NYC Open Data dataset page.
2. Locate the **Data Changelog** section.
3. Find the entries dated 13 November, 20 November, 27 November and 4 December 2026.
4. Select each corresponding historical entry and choose **Export Archive**.
5. Wait until the archive is ready, then download the CSV file.
6. Place the four CSV files directly inside the repository's `datasets/` directory.

The expected structure is:

```text
nyc-license-lakehouse/
└── datasets/
    ├── ptev-4hud_version_999.csv
    ├── ptev-4hud_version_1000.csv
    ├── ptev-4hud_version_1001.csv
    └── ptev-4hud_version_1002.csv
```

Do not rename the files. Their filenames are used by the ingestion procedure.

**Important:** downloading the current dataset export does not reproduce the historical snapshots used in this project. The four point-in-time exports must be obtained separately.

### 3.3 Verify the downloaded files

The expected file sizes, row counts and SHA-256 checksums are documented in:

`datasets/SOURCES.md`

Run the project's verification script from the repository root.

**Windows — PowerShell**

```powershell
py -3.12 datasets\verify_sources.py
```

**Linux / macOS**

```bash
python3.12 datasets/verify_sources.py
```

The script checks the file sizes, CSV data-row counts and SHA-256 hashes against the recorded source inventory.

A successful verification confirms that the local files match the expected snapshots. Do not silently replace a historical snapshot with a current export if verification fails.

### 3.4 Data directories

The main project directories are:

| Directory | Purpose |
|---|---|
| `datasets/` | Historical source CSV files and source inventory |
| `data/` | Local project data and demonstration-related files |
| `outputs/` | Analysis results and generated visualizations |
| `scripts/` | Pipeline execution and demonstration scripts |
| `src/lakehouse/` | Python implementation |
| `tests/` | Automated tests |
| `docs/` | Project documentation |

The Bronze ingestion procedure reads the historical CSV snapshots directly from `datasets/`. Copying them into another directory is not required.

## 4. Configure Python and install dependencies

All Python commands must be executed from the repository root.

### 4.1 Create a virtual environment

**Windows — PowerShell**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, allow it for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 4.2 Install dependencies

With the virtual environment activated:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The editable installation uses the dependencies defined by the project configuration. The `dev` extra includes the development dependencies, including pytest.

If only the runtime dependencies are needed, install them with:

```bash
python -m pip install -r requirements.txt
```

### 4.3 Verify the installation

```bash
python --version
python -m pip check
python -m pip show deltalake duckdb pyarrow
```

The main libraries should report:

| Library | Expected version |
|---|---|
| `deltalake` | 1.6.6 |
| `duckdb` | 2.0.0 |
| `pyarrow` | 26.0.1 |

## 5. Configure and start SeaweedFS

SeaweedFS provides the local S3-compatible object-storage service used by the Delta tables.

### 5.1 Create the environment file

Copy the supplied environment template.

**Windows — PowerShell**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS**

```bash
cp .env.example .env
```

The `.env.example` file contains the local storage configuration, including the S3 credentials, endpoint and bucket settings.

The local S3 endpoint is:

```text
http://localhost:8333
```

The project uses the `lakehouse` bucket.

Keep `.env` private. It is intended for local configuration and must not be committed to Git. The example credentials are for local development only and must not be reused in a publicly exposed or production environment.

### 5.2 Start SeaweedFS

From the repository root:

```bash
docker compose up -d
```

The Docker Compose configuration uses the SeaweedFS 4.48 image.

Check the service status:

```bash
docker compose ps
```

Inspect the logs if necessary:

```bash
docker compose logs --tail 50
```

Wait until the SeaweedFS service is running before executing the Python pipeline.

The storage service uses persistent data storage so that the lakehouse tables remain available across container restarts.

### 5.3 Stop SeaweedFS

To stop the service:

```bash
docker compose down
```

Do not use `docker compose down -v` when simply stopping the service. Removing the volumes deletes the persisted local storage data, including the Delta tables.

## 6. Execute the lakehouse pipeline

The baseline pipeline must be executed in this order:

**Bronze ingestion → Silver transformations → Gold construction → Validation → Analysis → Catalog generation**

Before proceeding, make sure that:

- The virtual environment is activated.
- SeaweedFS is running.
- The `.env` file exists at the repository root.
- The four source CSV files are present in `datasets/`.

### 6.1 Bronze ingestion

The Bronze writer is implemented in:

`src/lakehouse/ingestion/bronze_writer.py`

It uses the CSV reader to load the source data, adds the technical ingestion metadata and writes the resulting table to Delta Lake.

The Bronze Delta table is stored at:

```text
s3://lakehouse/bronze/license_applications
```

The table is partitioned by `_batch_id`. The writer rejects a batch ID that already exists, appends new batches and supports schema merging when the table already exists.

Run the following code to ingest the four baseline snapshots.

**Windows — PowerShell**

```powershell
@'
from pathlib import Path
from lakehouse.ingestion.bronze_writer import write_bronze_batch

batches = [
    ("datasets/ptev-4hud_version_999.csv", "batch_999"),
    ("datasets/ptev-4hud_version_1000.csv", "batch_1000"),
    ("datasets/ptev-4hud_version_1001.csv", "batch_1001"),
    ("datasets/ptev-4hud_version_1002.csv", "batch_1002"),
]

for source_path, batch_id in batches:
    result = write_bronze_batch(Path(source_path), batch_id)
    print(result)
'@ | python -
```

**Linux / macOS**

```bash
python - <<'PY'
from pathlib import Path
from lakehouse.ingestion.bronze_writer import write_bronze_batch

batches = [
    ("datasets/ptev-4hud_version_999.csv", "batch_999"),
    ("datasets/ptev-4hud_version_1000.csv", "batch_1000"),
    ("datasets/ptev-4hud_version_1001.csv", "batch_1001"),
    ("datasets/ptev-4hud_version_1002.csv", "batch_1002"),
]

for source_path, batch_id in batches:
    result = write_bronze_batch(Path(source_path), batch_id)
    print(result)
PY
```

The Bronze layer preserves the source records and adds the technical metadata columns:

- `_source_file`: identifies the original source file.
- `_ingested_at`: records the ingestion timestamp.
- `_batch_id`: identifies the ingested batch and is used for partitioning.

The four baseline source snapshots contain **263,535 records** in total.

**Important:** this is the initial ingestion procedure. The writer refuses batch IDs that already exist in Bronze. Do not rerun it against an already populated table containing these batches. Use a fresh storage environment for a clean baseline reproduction.

### 6.2 Silver transformations

After Bronze ingestion, execute:

```bash
python scripts/run_silver.py
```

The Silver pipeline:

- Processes batches that have not already been registered as processed.
- Applies the project's data-quality rules.
- Handles duplicate and repeated records.
- Performs incremental reconciliation using Delta operations.
- Updates quality and lineage metadata.

The main Silver table is stored at:

```text
s3://lakehouse/silver/license_applications
```

The project also maintains reference and governance tables, including business-category reference data, data-quality logs, Silver lineage information and processed-batch metadata.

Records that fail rejection rules are designed to be routed to quarantine. Quality flags do not necessarily result in rejection: flagged records can remain in Silver when they do not violate a rejection rule.

### 6.3 Build Gold

Execute:

```bash
python scripts/build_gold.py
```

The Gold layer contains four analytical aggregate tables:

| Table | Purpose |
|---|---|
| Monthly applications | Application trends over time |
| Applications by category | Distribution across business categories |
| Applications by borough | Geographic distribution |
| Processing time | Application processing-time analysis |

The aggregates are built from Silver.

### 6.4 Validate Gold

Execute:

```bash
python scripts/validate_gold.py
```

The validation checks:

- Reconciliation between Silver and Gold.
- Aggregate-key uniqueness.
- Processing-time consistency.
- Validity of the generated aggregate tables.

A successful validation ends with:

```text
GOLD VALIDATION PASSED
```

### 6.5 Run the analytical scenarios

Execute:

```bash
python scripts/run_analysis.py
```

The script runs the project's six SQL-based business-analysis scenarios.

Generate the corresponding charts:

```bash
python scripts/plot_analysis.py
```

The generated visualizations are saved under:

```text
outputs/visualizations/
```

### 6.6 Generate the table catalog

Execute:

```bash
python scripts/generate_catalog.py
```

The script generates the lakehouse table catalog from the available table metadata, including table schemas, versions and row counts.

## 7. Tests and lakehouse demonstrations

### 7.1 Automated tests

Run the automated test suite from the repository root:

```bash
python -m pytest
```

### 7.2 Lakehouse feature demonstrations

The project includes demonstrations of the six required Delta Lake capabilities.

| Capability | Demonstration |
|---|---|
| Schema evolution | `scripts/demo_schema_evolution.py` |
| Correction using MERGE and audit | `scripts/demo_correction_merge.py` |
| RGPD deletion | `scripts/demo_rgpd_deletion.py` |
| Constraint enforcement and atomicity | `scripts/demo_check_atomicity.py` |
| Transaction history | Delta transaction-history inspection |
| File optimization | `scripts/demo_optimization.py` |

The demonstrations cover schema changes, incremental corrections, time travel, deletion, transaction history, constraint enforcement, compaction and Z-order optimization.

Run a demonstration from the repository root, for example:

```bash
python scripts/demo_schema_evolution.py
```

The other demonstrations can be launched using their corresponding script names.

**Important precautions:**

- The schema-evolution demonstration adds a synthetic column named `demo_optional_score` and two synthetic records to the main Bronze table. It therefore changes the Bronze schema and row count. Run it only after completing and verifying the baseline pipeline.
- The correction demonstration uses an isolated synthetic dataset. Its correction is not a correction to an actual NYC application.
- The RGPD demonstration uses an isolated synthetic dataset to illustrate logical deletion, historical versions, physical removal and deletion tracking. It is not proof of full legal GDPR compliance.
- The atomicity demonstration tests an invalid write against a constraint and checks that the transaction is rejected without committing the valid part of the same batch.
- The transaction-history demonstration inspects the Delta transaction log, including versions, operations and metrics. It is performed through Delta table history inspection rather than a separate standalone demonstration script.
- The optimization demonstration measures changes in file counts after compaction and Z-ordering. A reduction in file count must not be presented as a measured improvement in query execution time unless that time was actually measured.

The schema-evolution demonstration is synthetic; it must not be interpreted as a real change in the NYC source dataset.

## 8. Expected results and verification

The following results distinguish the reproducible four-batch baseline from the additional incremental-ingestion demonstration.

### 8.1 Four-batch baseline

| Metric | Verified result |
|---|---:|
| Real source batches | 4 |
| Bronze source records | 263,535 |
| Silver records after processing | 68,885 |
| Rejected real-source records | 0 |

The Silver row count is lower than the Bronze row count because Silver applies deduplication and record-reconciliation logic.

Quality rules can flag records without rejecting them. Therefore, a flagged record is not necessarily excluded from Silver.

### 8.2 Additional incremental batch: 1003

A later source snapshot, `batch_1003`, was also used to demonstrate incremental processing.

Its local filename is:

```text
datasets/ptev-4hud_version_1003.csv
```

This file contains 65,869 source records. It is not committed to the repository and is not required to reproduce the four-batch baseline.

If the same snapshot is available, it can be ingested separately.

**Windows — PowerShell**

```powershell
python -c "from pathlib import Path; from lakehouse.ingestion.bronze_writer import write_bronze_batch; print(write_bronze_batch(Path('datasets/ptev-4hud_version_1003.csv'), 'batch_1003'))"
```

**Linux / macOS**

```bash
python -c "from pathlib import Path; from lakehouse.ingestion.bronze_writer import write_bronze_batch; print(write_bronze_batch(Path('datasets/ptev-4hud_version_1003.csv'), 'batch_1003'))"
```

Then rerun the downstream pipeline:

```bash
python scripts/run_silver.py
python scripts/build_gold.py
python scripts/validate_gold.py
```

In the verified execution of this additional batch:

| MERGE metric | Result |
|---|---:|
| Source records | 65,869 |
| Accepted records | 65,869 |
| Quarantined records | 0 |
| Inserted records | 1,042 |
| Updated records | 64,827 |
| Deleted records | 0 |

The Silver table then contained **69,927 records**.

These results describe the additional batch 1003 execution, not the original four-batch baseline.

### 8.3 Gold verification

The Gold validation script is the main verification step:

```bash
python scripts/validate_gold.py
```

The verified execution after processing batch 1003 produced:

| Gold table | Rows |
|---|---:|
| Monthly applications | 449 |
| Applications by category | 851 |
| Applications by borough | 375 |
| Processing time | 1,063 |

These counts describe that particular execution state. They may differ if the processed batch set or table history changes.

## 9. Troubleshooting

| Problem | What to check |
|---|---|
| Docker service does not start | Confirm that Docker Desktop or Docker Engine is running. Inspect `docker compose logs`. |
| Python cannot connect to storage | Confirm that SeaweedFS is running and that the configured endpoint is `http://localhost:8333`. |
| Environment variables are missing | Confirm that `.env` exists at the repository root and was copied from `.env.example`. |
| CSV file not found | Verify the four filenames and ensure the files are directly inside `datasets/`. |
| Source verification fails | Compare the local files with `datasets/SOURCES.md`. Check the historical revision and SHA-256 hashes. |
| A batch already exists | The batch was previously ingested. Do not repeat the same Bronze ingestion against the existing table. |
| Python import error | Activate `.venv` and verify that the project dependencies were installed. |
| Delta table not found | Check whether the preceding pipeline stage completed successfully and whether SeaweedFS is running. |
| Gold validation fails | Confirm that Silver completed successfully, rebuild Gold and rerun validation. |
| Historical versions cannot be read | Check whether a demonstration or maintenance operation ran `VACUUM`. Removed files cannot be recovered through time travel. |

Useful Docker commands:

```bash
docker compose ps
docker compose logs
docker compose down
```

Do not delete Docker volumes or Delta table data as a routine troubleshooting measure. Doing so removes the existing local lakehouse and requires rebuilding it from the source files.

## 10. Reproduction notes and limitations

- The four weekly snapshots are point-in-time exports, not a complete event log. A record missing from a later snapshot cannot automatically be interpreted as a deletion.
- Historical source files are not committed to Git. They must be obtained separately and verified before ingestion.
- The current dataset export endpoint does not reproduce the historical snapshots used in the baseline.
- Quality rules can flag coordinate or date anomalies without rejecting the corresponding records.
- The verified four-batch baseline produced zero rejected real-source records. The quarantine mechanism is implemented, but it was not populated by those baseline batches.
- The correction, deletion, constraint and optimization demonstrations use synthetic data. Their outputs must not be presented as modifications to the original NYC source records.
- The schema-evolution demonstration also uses synthetic data, but it changes the main Bronze table by adding a demonstration column and two synthetic records.
- The local S3 endpoint uses HTTP and development credentials. This configuration is intended for local coursework, not public or production deployment.
- `VACUUM` physically removes files required by older Delta versions. Once removed, those versions may no longer be available for time travel.
- The project assumes a single writer for a given Delta table. Concurrent writes require additional coordination and are outside the scope of this local setup.

## 11. Project references

- **GitHub repository:** https://github.com/eya-sghaier/nyc-license-lakehouse
- **Dataset:** [NYC DCWP License Applications](https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud)
- **Source inventory and checksums:** `datasets/SOURCES.md`
- **Project overview:** `README.md`
- **Project requirements:** `PROJECT_REQUIREMENTS.md`
- **Technical decisions:** `TECHNICAL_DECISIONS.md`
- **Demonstration documentation:** `docs/demonstrations/`
- **Governance documentation:** `docs/governance.md`
- **Contribution matrix:** `docs/CONTRIBUTIONS.md`
- **Delta Lake:** https://delta.io/
- **delta-rs:** https://github.com/delta-io/delta-rs
- **DuckDB:** https://duckdb.org/
- **Apache Arrow:** https://arrow.apache.org/
- **SeaweedFS:** https://github.com/seaweedfs/seaweedfs
- **GDPR, Article 17:** https://eur-lex.europa.eu/eli/reg/2016/679/oj

---

**End of installation and reproduction guide.**