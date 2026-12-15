# CHECK Constraint and Transaction Atomicity

## 1. Objective

Demonstrate how a Delta Lake CHECK constraint rejects invalid data and preserves the table's previous committed state when a write fails.

## 2. Test isolation

The demonstration uses a dedicated Delta table with synthetic records. It does not modify the production Bronze, Silver or Gold tables.

The initial table contains:

| Record ID | Amount |
|---|---:|
| A001 | 100 |
| A002 | 250 |

A CHECK constraint is then added:

```sql
amount >= 0
```

## 3. Demonstration procedure

1. Create the Delta table with two valid records.
2. Add the `amount_non_negative` CHECK constraint.
3. Record the current table version and row count.
4. Attempt to append a third record with amount `-50`.
5. Verify that Delta rejects the invalid write.
6. Compare the table version, row count and record IDs before and after the failed operation.

## 4. Verified results

| Check | Before invalid write | After invalid write |
|---|---:|---:|
| Delta version | 1 | 1 |
| Row count | 2 | 2 |
| Record IDs | A001, A002 | A001, A002 |

The invalid write raised a `DeltaError`:

`Invalid data found: 1 rows failed validation check.`

The table version remained at 1, and no invalid record was added.

<badge color="success">Demonstration passed</badge>

## 5. Interpretation

The CHECK constraint enforces a data validity condition at the Delta table level.

The rejected write did not produce a new committed table version. The two previously committed records remained unchanged.

This demonstrates the atomicity of the failed write: the invalid operation did not leave a partially committed result in the table.

## 6. Limitations

- The test uses a small synthetic dataset.
- The constraint checks only the specified condition; it does not replace the full Silver quality rules.
- The demonstration verifies one failed append, not every possible concurrent-write or failure scenario.

## 7. Implementation

Script: `scripts/demo_check_atomicity.py`

The script creates an isolated table, adds the constraint, attempts an invalid write and checks that the table version and records remain unchanged.