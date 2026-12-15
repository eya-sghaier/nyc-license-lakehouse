# Correction Through MERGE, Audit and Time Travel

## 1. Objective

Demonstrate how a correction to an application record can be propagated from Bronze to Silver using Delta Lake MERGE.

The demonstration also verifies that:
- The previous Silver state remains accessible through time travel.
- The corrected value becomes the current Silver value.
- An audit record captures the correction.

## 2. Test isolation

The demonstration uses synthetic data and dedicated Delta tables. It does not modify the production Bronze or Silver tables.

The test run used:

- Run ID: `20261215T050609831043Z`
- Bronze: `s3://lakehouse/demo/correction_audit/20261215T050609831043Z/bronze`
- Silver: `s3://lakehouse/demo/correction_audit/20261215T050609831043Z/silver`
- Audit: `s3://lakehouse/demo/correction_audit/20261215T050609831043Z/audit`

## 3. Demonstration procedure

1. Create an initial synthetic application record with status `Submitted` in Bronze.
2. Add a corrected version of the same record with status `Approved`.
3. Load the initial record into Silver.
4. Apply a Delta MERGE using the record identifier.
5. Record the correction in a separate audit table.
6. Compare the current Silver state with its previous version using Delta time travel.

## 4. Verified results

| Check | Result |
|---|---|
| Bronze version | 1 |
| Bronze records | 2 |
| Silver version before correction | 0 |
| Silver version after correction | 1 |
| Previous status | `Submitted` |
| Current status | `Approved` |
| Historical status retrieved | `Submitted` |
| Current status retrieved | `Approved` |
| Audit table | Created successfully |

Before correction, Silver contained one record with status `Submitted`.

After MERGE, the same record had status `Approved`. The historical Silver version still returned the original `Submitted` value.

The audit table was successfully written at the dedicated audit path.

## 5. Interpretation

The demonstration confirms that Delta MERGE can update an existing Silver record without creating a second current record for the same identifier.

Delta time travel provides access to the earlier committed state as long as the required historical data files remain available.

The audit table provides a separate record of the correction, complementing Delta transaction history.

## 6. Limitations

- The test uses synthetic data and isolated demonstration tables.
- It does not modify or correct the real NYC DCWP dataset.
- Historical reads depend on the availability of the underlying data files and transaction history.
- The demonstration does not establish a complete production audit or regulatory compliance process.

## 7. Implementation

Script: `scripts/demo_correction_merge.py`

The demonstration creates a separate path for each run and verifies the before-and-after states, historical read and audit output.