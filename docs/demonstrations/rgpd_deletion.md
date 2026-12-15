# RGPD Deletion and VACUUM

## 1. Objective

Demonstrate the logical deletion of a synthetic subject's records from the Bronze, Silver and Gold layers, maintain a deletion registry, and verify the effect of VACUUM on historical data.

## 2. Test isolation

The demonstration uses dedicated Delta tables and synthetic subjects. It does not delete any real NYC DCWP records or modify the production lakehouse tables.

Two synthetic subjects are used:
- `SUBJECT-001`: the subject selected for deletion.
- `SUBJECT-002`: a control record that must remain available.

## 3. Demonstration procedure

1. Create synthetic records in the Bronze, Silver and Gold demonstration tables.
2. Confirm that both subjects are present.
3. Delete `SUBJECT-001` from each current table.
4. Record the deletion in a separate deletion registry.
5. Read the previous table versions before VACUUM.
6. Run VACUUM with zero retention, using the demonstration-only configuration.
7. Attempt to read the old versions again.
8. Verify that `SUBJECT-002` remains in the current tables.

## 4. Verified results

| Check | Result |
|---|---|
| Bronze logical deletion | 1 record removed |
| Silver logical deletion | 1 record removed |
| Gold logical deletion | 1 record removed |
| Deletion registry | 3 records created |
| Historical reads before VACUUM | Successful in all three layers |
| Old files removed by VACUUM | 1 file per table |
| Historical reads after VACUUM | Failed because old files were unavailable |
| Remaining control subject | `SUBJECT-002` retained |

Before VACUUM, the previous versions could still be read and returned the historical records.

After VACUUM, attempts to read those old versions raised `FileNotFoundError`, because the required historical Parquet files had been removed.

The current versions retained `SUBJECT-002`.

## 5. Interpretation

The demonstration distinguishes logical deletion from physical removal of historical data files.

A Delta DELETE changes the current table state, but older versions may remain readable while their underlying files are retained.

VACUUM removes eligible obsolete files. Consequently, historical reads that depend on those files may no longer be possible.

The deletion registry provides a separate record of the deletion operations performed across the three layers.

## 6. Important limitations and safety

- This is an isolated technical demonstration using synthetic data.
- Zero-retention VACUUM was used only to demonstrate historical file removal.
- Zero-retention VACUUM is not a recommended production setting.
- The test does not prove complete RGPD compliance or deletion from backups, external copies, logs, caches or other storage systems.
- A production deletion process would need to identify and handle all relevant copies and retention obligations.

## 7. Implementation

Script: `scripts/demo_rgpd_deletion.py`

The script creates isolated Bronze, Silver and Gold tables, performs the deletions, writes the deletion registry, checks historical reads, executes VACUUM and verifies the remaining current records.