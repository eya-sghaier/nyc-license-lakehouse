# Source Data Inventory

## 1. Primary dataset

Name: License Applications
Publisher: NYC Department of Consumer and Worker Protection (DCWP)
Dataset ID: ptev-4hud

Official dataset page:
https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

Current public CSV export endpoint:
https://data.cityofnewyork.us/api/v3/views/ptev-4hud/export.csv

The current export endpoint returns the public dataset at the time
of download. It is not a historical revision-specific snapshot.

## 2. Initial pipeline scope — four successive real batches

Only the following four versioned CSV snapshots are initial inputs
to the implemented Bronze -> Silver -> Gold pipeline.

| File | Source version date | Data rows | Size (bytes) | SHA-256 |
|---|---|---:|---:|---|
| ptev-4hud_version_999.csv | 13 Nov 2026 | 65887 | 18594789 | 93e1d6ca0dc02971cfa5003072f838f4676172e5eb906b2cffc1c95af847f6a6 |
| ptev-4hud_version_1000.csv | 20 Nov 2026 | 65886 | 18593385 | 395cf832e683c9603295ed5b0257861862bd9321133a85e66bc7e87eb62e6931 |
| ptev-4hud_version_1001.csv | 27 Nov 2026 | 65885 | 18587154 | 957f424bdeec1ea1562c36eb5123e35226f8df2dc56a0ada638f30464a0fbd9c |
| ptev-4hud_version_1002.csv | 4 Dec 2026 | 65877 | 18579773 | 668d845759d737ce2e1e25ffe91148770a2a71b7afdaca9378038c3f26f95aa3 |

The dates above identify the source versions, not necessarily the
local download dates. Local retrieval dates were not recorded.

These four snapshots are successive weekly batches. Their actual
row counts and file hashes were calculated locally.

## 3. Supporting investigation sources — not initial pipeline inputs

The following files were used or retained for source investigation.
They are not part of the initial four-batch ingestion pipeline.

| File | Role | Data rows | Size (bytes) | SHA-256 |
|---|---|---:|---:|---|
| ptev-4hud_version_962.csv | Historical April snapshot | 95438 | 27156192 | f0bd692494777df6d728f402a8129808fb580114a13522463d66ab412f971b29 |
| ptev-4hud_version_968.csv | Historical April snapshot | 95073 | 27045467 | 51bac74a3ab7e5d6f40719ec35b2290e69d73e51e0cac52bb21ce6a6462ddb43 |
| Archived_License_Applications.csv | Historical archive | 467899 | 85986408 | 1a20275aec68ce44c0fe74b449fefeb689aab5fcb2b4b41322a8cb952897b66c |

The archive and April snapshots are retained for investigation,
historical comparison and possible future extensions. They must not
be silently mixed into the initial pipeline.

## 4. Reference documentation

| File | Role | Size (bytes) | SHA-256 |
|---|---|---:|---|
| DCWP_License_Applications_Data_Dictionary.xlsx | Official field reference workbook | 102403 | fa4641f2e910be41db838e1d78dc13b6e2310a0f9823ffc679e7aad71ea98cb |

Use this workbook to verify field definitions, allowed values and
semantic mappings before implementing transformations.

## 5. Excluded general exports

The following general downloads are not required and are excluded
from the project scope:

- License_Applications_20261204.csv
- License_Applications_20261205.xlsx

They are not substitutes for the four versioned historical snapshots.

## 6. Historical snapshot reproducibility

The versioned snapshots were obtained from the dataset's historical
version information.

Their exact revision-specific download URLs must be recorded from
the corresponding version export pages when available.

Do not substitute the current export for an older snapshot:
the current export does not reproduce the historical state.

If a historical version cannot be downloaded again, record that
limitation and preserve the original local file as a source artifact.
Do not claim fresh-clone reproducibility for an unavailable source.

## 7. Licence and attribution

The applicable data terms and attribution requirements must be
verified from the official NYC Open Data source before final delivery.

Do not assume a specific Creative Commons or SPDX licence without
evidence.

## 8. Integrity verification

Run from the project root:

    py -3.12 datasets/verify_sources.py

This reports file sizes, CSV data-row counts and SHA-256 hashes.

The metadata above reflects the local verification performed on
6 December 2026. Re-run the script if any retained source file changes.
