# Technical Decisions

This document records decisions, their rationale and their status.
Proposed decisions are not treated as implemented features.

## TD-001 — Repository root

Status: Decided

Use the existing Project directory as the Git repository root.

Rationale:
It already contains the assignment material, source dataset
and investigation directory.

## TD-002 — Local execution

Status: Decided

Use a local CPU-based environment with Docker.

Rationale:
The assignment does not require a cloud account, Spark or Java.

## TD-003 — Storage architecture

Status: Planned

Use SeaweedFS as local S3-compatible object storage and Delta Lake
for transactional tables.

Rationale:
This satisfies the required local Lakehouse architecture.

## TD-004 — Preserve raw sources

Status: Decided

Keep original source files unchanged in the investigation/source area
and preserve source-specific records in Bronze.

Rationale:
Source reconciliation and historical comparisons require traceability.

## TD-005 — Duplicate application IDs

Status: Investigation finding

Do not assume application_id is unique.
Do not blindly remove duplicate records.

Rationale:
Recent snapshots contain duplicate-ID groups with differing
record attributes.

The Silver resolution strategy remains to be designed and tested.
Any provisional use of application_id as a merge key must be
limited to records shown to be unambiguous.

## TD-006 — Archive and current source reconciliation

Status: Investigation finding

Do not blindly concatenate the archive and current dataset.

Rationale:
Shared application IDs can have differing attributes, including
submission dates, business names and licence numbers.

The initial implementation will prioritise the four recent weekly
snapshots. Historical archive integration is deferred until the
recent-snapshot pipeline works.

The archive remains available as an investigated source and may
be integrated later if it adds sufficient value.

## TD-007 — Schema evolution demonstration

Status: Proposed

Use a controlled later batch to introduce a new field if the
available source snapshots do not naturally demonstrate a
suitable schema change.

Rationale:
The demonstration must show Delta schema evolution clearly
without falsely claiming that the source snapshots naturally
contain the simulated change.

## TD-008 — Git data exclusions

Status: Partially verified

Exclude raw CSV/XLSX datasets and runtime data from Git.
Preserve investigation scripts and documentation.

The raw CSV/XLSX and data/ exclusions were checked using
git check-ignore. The initial commit was also inspected to confirm
that raw datasets and course PDFs were not included.

The .env exclusion rule and .venv exclusion will be checked
again during environment setup.

Rationale:
Avoid large data commits and accidental exposure of local
configuration while retaining useful reproducibility material.

## TD-009 — Batch model

Status: Proposed

Treat each downloaded weekly snapshot as a separate ingestion batch.
Preserve each source snapshot in Landing and retain its batch
identity in Bronze.

Silver will represent the reconciled analytical state using
incremental processing.

Rationale:
This allows successive snapshots to be processed and compared
without losing source history.

## TD-010 — Historical archive scope

Status: Deferred

Do not make historical archive integration a prerequisite for
the first working pipeline.

Rationale:
The four recent snapshots provide successive real batches and
allow the main ingestion and incremental-processing workflow
to be developed first.

## TD-011 — Physical deletion demonstration

Status: Planned

Use isolated synthetic records for the physical deletion and
VACUUM demonstration.

Capture evidence of logical deletion and historical retention
before performing physical cleanup.

Do not weaken retention safeguards on the main project tables
without a justified and documented reason.

Rationale:
The demonstration must show the difference between logical
deletion and physical removal while protecting the main dataset.
## TD-012 — Initial pipeline source scope

Status: Decided

Use exactly four successive versioned weekly snapshots as the
initial pipeline batches:

- Version 999 — 13 November 2026.
- Version 1000 — 20 November 2026.
- Version 1001 — 27 November 2026.
- Version 1002 — 4 December 2026.

The general current CSV/XLSX downloads are excluded.

The April snapshots and historical archive remain investigation-only
sources. The official data dictionary is retained as reference
documentation.

Rationale:
The four successive weekly snapshots provide real historical batches
for incremental ingestion and comparison. Keeping the initial pipeline
scope focused avoids mixing different source exports and historical
data models before the recent-snapshot pipeline is validated.

## TD-013 — Source metadata and integrity

Status: Implemented, subject to final verification

Record the actual file size, CSV row count and SHA-256 hash of every
retained CSV/XLSX source artifact in datasets/SOURCES.md.

Rationale:
This makes the local source artifacts identifiable and helps detect
accidental changes during development and delivery.

## TD-014 — SeaweedFS as local S3-compatible object storage

Status: Accepted

Decision:
Use SeaweedFS 4.48 in its Mini all-in-one configuration as the project's
local S3-compatible object storage.

Configuration:
- Docker image: `chrislusf/seaweedfs:4.48`
- S3 endpoint: `http://localhost:8333`
- Bucket: `lakehouse`
- Host binding: `127.0.0.1:8333`
- Persistent storage: Docker named volume mounted at `/data`
- Credentials: local `.env` file, excluded from Git
- Delta Lake storage access: delta-rs S3 storage options
- HTTP access is explicitly enabled for the local endpoint.
- Virtual-hosted-style requests are disabled.

Verification:
A diagnostic Delta table was successfully written and read through the
S3 endpoint. After restarting the SeaweedFS container, the same table
and its two records were successfully recovered.

Trade-off:
The single-container deployment is suitable for this local academic
project. It does not provide production-grade high availability.