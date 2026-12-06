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
