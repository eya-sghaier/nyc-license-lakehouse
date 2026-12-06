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

The Silver resolution strategy remains to be designed.

## TD-006 — Archive and current source reconciliation

Status: Investigation finding

Do not blindly concatenate the archive and current dataset.

Rationale:
Shared application IDs can have differing attributes, including
submission dates, business names and licence numbers.

The reconciliation and precedence strategy remains to be designed.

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

Status: Implemented, pending verification

Exclude raw CSV/XLSX datasets and runtime data from Git.
Preserve investigation scripts and documentation.

Rationale:
Avoid large data commits while retaining useful reproducibility material.
