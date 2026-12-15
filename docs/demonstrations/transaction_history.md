# Delta Transaction History

## 1. Objective

Inspect Delta Lake transaction history to understand how table versions record committed operations.

This verification uses the Silver table created by the correction demonstration.

## 2. Test source

The history was inspected on the isolated correction demonstration table:

`s3://lakehouse/demo/correction_audit/20261215T050609831043Z/silver`

The table contains two committed versions.

## 3. Verified transaction history

| Version | Operation | Read version | Added files | Removed files | Added rows | Updated rows |
|---|---|---:|---:|---:|---:|---:|
| 0 | WRITE | — | 1 | 0 | 1 | — |
| 1 | MERGE | 0 | 1 | 1 | — | 1 |

Additional information from the MERGE transaction:

- Deleted rows: 0.
- Copied rows: 0.
- Output rows: 1.
- Files scanned: 1.
- Files skipped: 0.
- Execution time: 45 ms.
- Scan time: 17 ms.
- Engine: delta-rs `py-1.6.6`.

The initial WRITE created the first Silver version. The MERGE transaction read version 0 and committed version 1, replacing the previous file with the corrected record.

## 4. Interpretation

Delta transaction history provides a record of committed table operations, including their versions and operation metrics.

The history confirms that the correction was committed as a MERGE rather than as an unrelated new table.

Combined with time travel, the transaction log helps explain how the table changed between versions.

## 5. Limitations

- The history was inspected on an isolated synthetic demonstration table.
- The recorded execution metrics describe this test run and are not general performance benchmarks.
- Transaction history does not replace a business-level audit table: it describes table operations, not necessarily the reason a correction was requested.
- Historical data reads can become unavailable after the corresponding data files are removed by VACUUM.

## 6. Verification

The transaction history was inspected using `DeltaTable.history()`.

The WRITE and MERGE versions and their operation metrics were manually verified.

No separate transaction-history demonstration script was created; the history inspection reused the table produced by `scripts/demo_correction_merge.py`.