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


