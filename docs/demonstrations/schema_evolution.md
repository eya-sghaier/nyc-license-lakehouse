# Demonstration — Delta Lake Schema Evolution

## Objective

Demonstrate how Delta Lake can evolve an existing table schema
when a later batch introduces a new column.

The four real NYC License Applications snapshots have the same
source schema. Therefore, this demonstration uses synthetic data
and is not presented as a natural source-schema change.

## Initial state

- Bronze table: `s3://lakehouse/bronze/license_applications`
- Initial Delta version: 5
- Initial columns: 38
- Original records: 263,535
- Partition column: `_batch_id`

## Simulated schema change

A synthetic batch was created with:

- Batch ID: `batch_schema_evolution_demo`
- Source filename: `SIMULATED_SCHEMA_EVOLUTION.csv`
- New column: `demo_optional_score`
- Data type: `int64`

Two synthetic records were appended:

| Application ID | demo_optional_score |
|---|---:|
| SCHEMA_DEMO_001 | 0 |
| SCHEMA_DEMO_002 | 1 |

The write used Delta Lake `schema_mode="merge"`.

## Verification

| Check | Result |
|---|---:|
| Final Delta version | 6 |
| Final columns | 39 |
| Original records | 263,535 |
| Original records with NULL in new column | 263,535 |
| Synthetic records | 2 |
| Synthetic values | 0 and 1 |
| Final total records | 263,537 |

All four original batch counts remained unchanged.

## Interpretation

The new column was added to the existing Delta table without
rewriting the original source records.

Historical records contain NULL because the field did not exist
when those records were ingested. The synthetic records contain
explicit values, including zero.

NULL and zero are therefore distinct: NULL represents a missing
value, while zero is an assigned value.

## Limitations

- The new column and records are synthetic.
- The demonstration does not establish that the NYC source
  naturally introduced this field.
- Synthetic records must be excluded from normal business
  analytics and Silver processing.
- The demonstration was performed on the project's local
  single-node SeaweedFS deployment.
- This is a one-time demonstration against the existing Bronze table. Do not rerun it against the already-evolved table.