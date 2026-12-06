# Project Roadmap

## Phase 0 — Investigation and preparation
Status: Completed

- Select and investigate the dataset.
- Inspect source schemas and dictionary.
- Compare historical and recent snapshots.
- Investigate duplicates and archive overlap.
- Inspect the development environment.

## Phase 1 — Repository foundation
Status: In progress

- [x] Inspect project directory.
- [x] Decide repository root and structure.
- [x] Create initial directories.
- [x] Create .gitignore.
- [x] Create README and project context.
- [ ] Complete initial documentation.
- [ ] Verify Git exclusions.
- [ ] Initialise Git and create initial commit.

## Phase 2 — Python environment
Status: Not started

- Verify required package versions and compatibility.
- Create project virtual environment.
- Install pinned dependencies.
- Verify imports and versions.
- Document installation.

## Phase 3 — Storage foundation
Status: Not started

- Configure SeaweedFS.
- Verify S3-compatible access.
- Configure Delta Lake storage access.
- Test a small Delta table.

## Phase 4 — Bronze
Status: Not started

- Prepare Landing Zone.
- Implement batch ingestion.
- Preserve source lineage.
- Implement idempotency.
- Demonstrate schema evolution.

## Phase 5 — Silver
Status: Not started

- Reconcile source schemas.
- Define cleaning and standardisation rules.
- Implement quality checks.
- Implement quarantine.
- Implement incremental APPEND and MERGE.
- Record quality and lineage metrics.

## Phase 6 — Gold
Status: Not started

- Define business aggregates.
- Implement at least three Gold tables.
- Implement affected-partition recalculation.
- Validate results.

## Phase 7 — Analytics
Status: Not started

- Query Gold using DuckDB.
- Answer business questions.
- Export CSV results.
- Generate visualisations.
- Interpret results and limitations.

## Phase 8 — Governance and demonstrations
Status: Not started

- Quality journal.
- Lineage journal.
- Deletion registry.
- Table catalogue.
- Complete six mandatory demonstrations.

## Phase 9 — Validation and delivery
Status: Not started

- Automated tests.
- Fresh-clone reproducibility test.
- Final technical documentation.
- Installation guide.
- Presentation.
- Five-minute demonstration video.
- Final review.
