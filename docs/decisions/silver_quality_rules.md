# Silver Layer — Data Quality Rules

## 1. Purpose and scope

This document specifies the seven data quality rules applied when transforming the NYC Department of Consumer and Worker Protection (DCWP) License Applications dataset from Bronze to Silver.

The rules are evaluated independently for each ingested batch. They determine whether a record can enter Silver, whether a field must be corrected, or whether an anomaly should be retained as a quality flag.

The implementation uses the following composite business key:

- `application_id`
- `business_unique_id`

`application_id` alone is not sufficient because the source contains three duplicated application IDs associated with different businesses. The composite key was verified as complete and unique in all four source snapshots.

## 2. Quality rules

### 2.1 Rejection rules

A record violating any of Q01–Q05 is excluded from Silver and written to the quarantine table.

| Rule | Condition | Action | Reason |
|---|---|---|---|
| Q01 | `application_id` or `business_unique_id` is missing. | Reject | The record cannot be reliably identified or matched across snapshots. |
| Q02 | The composite key occurs more than once within the same batch. | Reject all records sharing that key | Multiple records with the same business/application identity make the batch ambiguous. |
| Q03 | `submission_date` is missing. | Reject | The application cannot be placed on the submission timeline. |
| Q04 | `status` is missing. | Reject | The current application state cannot be interpreted. |
| Q05 | `business_category` is missing. | Reject | The record cannot be assigned to the business-category reference dimension. |

**Duplicate policy:** Q02 rejects every record belonging to a duplicated composite-key group. It does not select an arbitrary winner. This rule is applied within a batch, not across different weekly snapshots. Cross-batch changes are handled by the Silver MERGE.

### 2.2 Non-rejection rules

Q06 and Q07 do not remove records from Silver. They preserve the application record while correcting or flagging unreliable values.

| Rule | Condition | Action | Result |
|---|---|---|---|
| Q06 | Coordinates are incomplete, outside valid latitude/longitude ranges, or equal to `(0, 0)`. | Flag and null invalid coordinates | The application remains in Silver, but invalid coordinates are not used as valid geographic positions. |
| Q07 | `date_closed` is earlier than `submission_date`. | Flag | The application remains in Silver; `processing_days` is set to NULL for this inconsistent date interval. |

For Q06, the project also calculates `is_outside_project_bbox` for otherwise valid coordinates. The project-defined bounding box is latitude 40–41.5 and longitude -75 to -72.5. This is an analytical flag, not an official NYC boundary and not a rejection condition.

## 3. Treatment of missing values

Not every missing source value represents a data quality failure.

The following fields are allowed to remain NULL in Silver:

| Field | Why NULL is allowed |
|---|---|
| `license_number` | A license number may not yet exist for applications that are pending or have not resulted in an issued license. |
| `borough` | Blank borough values occur in the source and are not automatically treated as invalid. |
| `address_type` | The source contains records without this optional classification. |
| Latitude and longitude | Missing or invalid coordinates are retained as NULL after Q06 handling. |
| `date_closed` | Applications without a recorded closure date may still be active or otherwise unresolved. |
| Temporary operating letter fields | These fields are optional and are not required for every application. |

The implementation does not replace missing values with zero, fabricated categories, or invented dates.

## 4. Derived fields and corrections

The Silver transformation adds fields used for analysis, validation, and incremental processing.

| Field | Derivation or purpose |
|---|---|
| `record_id` | SHA-256 identifier derived from the composite business key. |
| `business_category_id` | Identifier linking the record to `dim_business_category`. |
| `processing_days` | Difference between closure date and submission date; NULL when the closure date is missing or precedes submission. |
| `submission_year` | Year extracted from `submission_date`. |
| `submission_month` | Month extracted from `submission_date`. |
| `submission_month_key` | Year-month key used for time-based grouping. |
| `is_renewal` | Indicates whether the application is a renewal. |
| `has_license_number` | Indicates whether a license number is present. |
| `has_invalid_coordinates` | Indicates whether Q06 detected invalid or incomplete coordinates. |
| `has_date_order_issue` | Indicates whether Q07 detected a closure date before the submission date. |
| `is_outside_project_bbox` | Indicates whether valid coordinates fall outside the project's analytical bounding box. |
| `_first_seen_batch_id` | First batch in which the composite key appeared in Silver. |
| `_last_seen_batch_id` | Most recent processed batch containing the record. |
| `_last_seen_at` | Processing timestamp associated with the latest observation. |

The source field `contact_phone` is excluded from Silver as a data-minimization decision. The synthetic `demo_optional_score` field used for the schema evolution demonstration is also excluded from Silver.

## 5. Quality monitoring

The pipeline writes one quality-log record for each rule and processed batch.

The table `governance/quality_log` contains:

- `_batch_id`: the evaluated batch.
- `rule_id`: Q01 through Q07.
- `description`: the evaluated condition.
- `evaluated_rows`: number of records evaluated.
- `affected_rows`: number of records affected by the rule.
- `action`: `rejected` or `flagged`.
- `recorded_at`: time at which the result was recorded.

The four real source batches produced 28 quality-log records: seven rules evaluated for each of four batches.

## 6. Observed results

The following results were obtained from the actual Silver quality log on 15 December 2026.

| Batch | Source rows | Q01–Q05 rejected | Q06 coordinate flags | Q07 date-order flags |
|---|---:|---:|---:|---:|
| `batch_999` | 65,887 | 0 | 8 | 41 |
| `batch_1000` | 65,886 | 0 | 8 | 42 |
| `batch_1001` | 65,885 | 0 | 8 | 43 |
| `batch_1002` | 65,877 | 0 | 8 | 44 |
| **Total evaluations** | **263,535** | **0** | **32** | **170** |

The totals for Q06 and Q07 represent batch-level occurrences, not distinct applications across the complete history. An application can occur in more than one weekly snapshot.

### Interpretation

- None of the four batches contained a missing composite key, duplicated composite key, missing submission date, missing status, or missing business category.
- Eight records per batch contained coordinates classified as incomplete, invalid, or `(0, 0)`. These records were retained with invalid coordinates set to NULL.
- Date-order anomalies increased from 41 in the first snapshot to 44 in the latest snapshot. They were flagged rather than removed.
- All 263,535 source-row observations were accepted by the Silver pipeline, with zero records written to quarantine.

These results describe the four supplied snapshots. They do not establish that future batches will have the same quality profile.

## 7. Incremental processing and duplicate handling

Silver is maintained as a Delta table using the composite business key.

For each batch:

1. The pipeline reads the corresponding Bronze records.
2. It evaluates Q01–Q07.
3. Records violating Q01–Q05 are written to quarantine.
4. Valid records are transformed and enriched.
5. Existing records are matched using the composite key.
6. New records are inserted and existing records are updated through Delta MERGE.
7. First-seen metadata is preserved while last-seen metadata is refreshed.
8. The processed-batch registry prevents an already processed batch from being processed again.

Absence from a later weekly snapshot is not treated as proof that an application was deleted. The pipeline does not automatically delete Silver records simply because they are absent from a newer source snapshot.

## 8. Known limitations

- Q02 rejects all records in a duplicated composite-key group; it does not attempt to distinguish exact duplicates from conflicting records.
- The project bounding box is an analytical filter and must not be interpreted as an official NYC jurisdiction boundary.
- The source represents application records and their current status, not a complete event history of every status transition.
- The quality results cover four historical snapshots only.
- A zero quarantine count does not mean that all optional fields are populated or that all records are free of anomalies. Q06 and Q07 demonstrate why flagged records are retained separately from rejected records.

## 9. Implementation references

- Silver transformation: `src/lakehouse/transformations/silver.py`
- Silver pipeline runner: `scripts/run_silver.py`
- Quality log: `governance/quality_log`
- Quarantine table: `silver/quarantine`
- Silver table: `silver/license_applications`
- Reference dimension: `silver/dim_business_category`
- Processed-batch registry: `silver/_metadata/processed_batches`
