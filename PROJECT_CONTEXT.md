# Project Context

## Project objective

Develop a local Data Lakehouse using NYC License Applications data.
The project covers data ingestion, storage, transformation,
data quality, governance and analytical processing.

## Team

- Eya Sghaier
- Mohamed Yassine Rekik

## Data source

NYC Open Data — License Applications
Publisher: NYC Department of Consumer and Worker Protection (DCWP)
Dataset ID: ptev-4hud

Official source:
https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

The project uses historical and recent source files.
Differences between source versions must be examined and handled
without losing traceability.

## Technical architecture

Landing -> Bronze -> Silver -> Gold -> DuckDB Analytics

- SeaweedFS: local S3-compatible object storage.
- Delta Lake: transactional data tables.
- Python: ingestion and transformation processes.
- DuckDB: analytical SQL queries.

## Development environment

- Windows 11
- Python 3.12 selected for the project environment
- Docker Desktop
- Local CPU-based execution

## Main constraints

- No cloud account requirement.
- No Spark or Java.
- Reproducible execution from a fresh Git clone.
- Preserve original source files.
- Document assumptions, limitations and technical decisions.

## Current status

Dataset investigation and environment inspection are complete.
The repository structure and initial documentation have been prepared.
Pipeline implementation has not started.

## Initial implementation scope

The dataset investigation included both recent snapshots and a
historical archive. However, the first implemented pipeline will
prioritise the four recent weekly snapshots:

- Version 999 — 13 November 2026
- Version 1000 — 20 November 2026
- Version 1001 — 27 November 2026
- Version 1002 — 4 December 2026

The historical archive remains an investigated source but is deferred
until the recent-snapshot pipeline works.

The four snapshots provide successive real ingestion batches.
A separate, documented simulation may be used to demonstrate
schema evolution if required.
