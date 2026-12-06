# Project Progress

Last updated: 2026-12-06

## Phase 0 — Dataset investigation

Status: Completed

- Selected NYC License Applications as the project dataset.
- Inspected historical and recent source files.
- Compared schemas and weekly snapshots.
- Investigated duplicate application IDs.
- Examined archive/current dataset overlap.
- Identified source reconciliation and status interpretation issues.
- Inspected the local development environment.

These activities concern dataset investigation only.
The Lakehouse pipeline has not yet been implemented.

## Phase 1 — Repository foundation

Status: Completed

- [x] Inspect project directory and source files.
- [x] Define repository structure.
- [x] Create initial directories and documentation.
- [x] Create project configuration and dependency files.
- [x] Configure .gitignore.
- [x] Verify Git exclusions for raw data and runtime files.
- [x] Initialise Git on the main branch.
- [x] Create initial commit.
- [x] Verify clean working tree.

A small documentation and configuration correction remains
before the Python environment phase.

## Phase 2 — Python environment

Status: Not started

- Verify dependency compatibility.
- Create the project virtual environment.
- Install required packages.
- Verify package versions and imports.

## Implementation status

The following components have not yet been implemented:

- SeaweedFS configuration.
- Delta Lake storage.
- Bronze ingestion.
- Silver transformations and quality checks.
- Gold aggregations.
- DuckDB analytics.
- Governance journals and catalogue.
- Mandatory demonstrations.
- Automated tests.

## Next action

Complete the repository documentation and configuration cleanup,
then prepare and verify the Python environment.

## Phase 2 — Python environment

Status: Complete

- Python 3.12.7 virtual environment created.
- Installed the required versions: deltalake 1.6.6, duckdb 2.0.0, pyarrow 26.0.1.
- Installed the project in editable mode.
- Verified package imports, project import, and dependency consistency (`pip check`).
- Confirmed `.venv` is ignored by Git.
- Removed UTF-8 BOMs from `pyproject.toml` and `requirements.txt` to ensure compatibility with TOML and packaging parsers.

## Phase 3 — Local object storage (SeaweedFS)

Status: Completed 

- [x] Verify Docker Engine and Docker Compose.
- [x] Pull and verify the pinned SeaweedFS 4.48 image.
- [x] Configure SeaweedFS through Docker Compose.
- [x] Expose the S3 endpoint on localhost only (`127.0.0.1:8333`).
- [x] Configure persistent storage using a Docker named volume.
- [x] Verify container startup and S3 endpoint availability.
- [x] Verify authenticated S3 access using local credentials.
- [x] Write a Delta Lake table to the SeaweedFS S3 bucket.
- [x] Read the Delta table and verify its contents.
- [x] Restart the SeaweedFS container and verify that the table remains readable.

Verification results:
- SeaweedFS image: `chrislusf/seaweedfs:4.48`
- S3 endpoint: `http://localhost:8333`
- Bucket: `lakehouse`
- Diagnostic table: `s3://lakehouse/_system/seaweedfs_connection_probe`
- Delta table version: `0`
- Rows recovered after restart: `2`
- Persistence test: PASSED

The deployment is a single-node local development setup, not a production high-availability configuration.
