# Local Data Lakehouse — NYC License Applications

## Project overview

This academic project implements a reproducible local Data Lakehouse
using open data from the NYC Department of Consumer and Worker Protection
(DCWP).

The project explores data ingestion, Delta Lake storage, data quality,
incremental transformations, governance and SQL analytics.

## Architecture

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

SeaweedFS provides local S3-compatible object storage.
Delta Lake provides transactional table management.
Python orchestrates the pipeline.
DuckDB performs analytical SQL queries.

## Technology stack

Versions required by the assignment:

- Python 3.11–3.13
- SeaweedFS 4.48
- Delta Lake: deltalake 1.6.6
- DuckDB 2.0.0
- PyArrow 26.0.1
- Docker
- Git

Compatibility will be verified before dependency installation.

## Repository structure

- datasets/: source investigation scripts and locally stored source files
- data/: local runtime data, excluded from Git
- src/: Lakehouse implementation
- scripts/: execution utilities
- tests/: automated tests
- docs/: technical documentation
- outputs/: generated analytical results

## Getting started

Installation and execution instructions will be added after
the environment and storage configuration are verified.

## Data source

NYC Open Data — License Applications

https://data.cityofnewyork.us/Business/License-Applications/ptev-4hud

## Project status

Initial repository foundation is being prepared.
The implementation has not started yet.

## Academic context

Data Engineering — I3
University of Sfax
Academic year 2026–2027

## Source data

Raw CSV and XLSX source files are excluded from Git.
See [datasets/SOURCES.md](datasets/SOURCES.md) for source references,
the local dataset inventory and reproducibility instructions.

A fresh clone must obtain the required source files before ingestion.
Historical snapshot availability must be checked separately from
the current public dataset export.
