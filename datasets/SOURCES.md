# Source Data Inventory

## 1. Primary dataset

**Name:** License Applications
**Publisher:** NYC Department of Consumer and Worker Protection (DCWP)
**Dataset ID:** `ptev-4hud`

Official dataset page:

https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

Current public CSV export endpoint:

https://data.cityofnewyork.us/api/v3/views/ptev-4hud/export.csv

The current export returns the dataset as it exists at the time of download. It does not reproduce an earlier historical revision.

## 2. Initial pipeline scope — four successive real batches

The initial Bronze-to-Silver-to-Gold pipeline uses only the following four versioned CSV snapshots.

| File | Source version date | Data rows | Size (bytes) | SHA-256 |
|---|---|---:|---:|---|
| `ptev-4hud_version_999.csv` | 13 Nov 2026 | 65,887 | 18,594,789 | `93e1d6ca0dc02971cfa5003072f838f4676172e5eb906b2cffc1c95af847f6a6` |
| `ptev-4hud_version_1000.csv` | 20 Nov 2026 | 65,886 | 18,593,385 | `395cf832e683c9603295ed5b0257861862bd9321133a85e66bc7e87eb62e6931` |
| `ptev-4hud_version_1001.csv` | 27 Nov 2026 | 65,885 | 18,587,154 | `957f424bdeec1ea1562c36eb5123e35226f8df2dc56a0ada638f30464a0fbd9c` |
| `ptev-4hud_version_1002.csv` | 4 Dec 2026 | 65,877 | 18,579,773 | `668d845759d737ce2e1e25ffe91148770a2a71b7afdaca9378038c3f26f95aa3` |

The dates identify the source versions, not the local download dates. Local retrieval dates were not recorded.

These snapshots represent four successive weekly versions of the public dataset. Their row counts, file sizes and SHA-256 hashes were calculated locally.

The four files contain **263,535 source records** in total.

## 3. Supporting investigation sources — not initial pipeline inputs

The following files were retained for dataset investigation, historical comparison and source analysis. They are not included in the initial four-batch ingestion pipeline.

| File | Role | Data rows | Size (bytes) | SHA-256 |
|---|---|---:|---:|---|
| `ptev-4hud_version_962.csv` | Historical April snapshot | 95,438 | 27,156,192 | `f0bd692494777df6d728f402a8129808fb580114a13522463d66ab412f971b29` |
| `ptev-4hud_version_968.csv` | Historical April snapshot | 95,073 | 27,045,467 | `51bac74a3ab7e5d6f40719ec35b2290e69d73e51e0cac52bb21ce6a6462ddb43` |
| `Archived_License_Applications.csv` | Historical archive | 467,899 | 85,986,408 | `1a20275aec68ce44c0fe74b449fefeb689aab5fcb2b4b41322a8cb952897b66c` |

These files were used to investigate historical coverage and changes in the dataset.

## 4. Reference documentation

| File | Role | Size (bytes) | SHA-256 |
|---|---|---:|---|
| `DCWP_License_Applications_Data_Dictionary.xlsx` | Official field reference workbook | 102,403 | `fa4641f2e910be41db838e1d78dc13b6e2310a0f9823ffc679e7aad71ea98cb` |

The data dictionary was used as a reference for field definitions, allowed values and semantic interpretation.

## 5. Excluded general exports

The following general downloads are not required by the initial pipeline:

- `License_Applications_20261204.csv`
- `License_Applications_20261205.xlsx`

They are not substitutes for the four versioned historical snapshots.

## 6. Historical snapshot reproducibility

The four initial source files are historical, version-specific snapshots. The current public CSV export endpoint cannot reproduce their earlier contents.

The exact revision-specific download URLs were not retained in the source inventory. Reproducibility of the original local inputs is therefore based on preserving the downloaded files and verifying them against the recorded file sizes, row counts and SHA-256 hashes.

A fresh download from the current export endpoint must not be treated as an equivalent replacement for one of these historical snapshots.

## 7. Licence and attribution

The dataset is published through NYC Open Data by the NYC Department of Consumer and Worker Protection.

This inventory does not assign a separate licence identifier or assume a specific Creative Commons or SPDX licence. The applicable terms and attribution information should be taken from the official dataset page:

https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

## 8. Integrity verification

The project includes `datasets/verify_sources.py` to calculate and report local source-file sizes, CSV data-row counts and SHA-256 hashes.

Run the verification from the project root.

**Windows — PowerShell**

```powershell
py -3.12 datasets\verify_sources.py
```

**Linux and macOS**

```bash
python3.12 datasets/verify_sources.py
```

The recorded metadata reflects the local verification performed on 6 December 2026. If a source file changes, run the verification script again and compare the resulting values with this inventory.
