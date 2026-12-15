# Analysis Scenarios and Results

## 1. Overview

The project uses DuckDB to query four Gold Delta tables generated from the Silver layer:

| Gold table | Purpose |
|---|---|
| `gold/applications_monthly` | Monthly application aggregates |
| `gold/applications_by_category` | Aggregates by business category and application attributes |
| `gold/applications_by_borough` | Geographic aggregates |
| `gold/processing_time` | Processing-time statistics |

The six business scenarios are executed by `scripts/run_analysis.py`. Each query is exported as a CSV file under `outputs/analysis/`.

The analysis uses the four ingested source snapshots and the resulting Silver dataset. The current Silver table contains **68,885 records**.

## 2. Business analysis scenarios

### S01 — Monthly application trends

**Business question:** How does application activity evolve over time?

**SQL query:**

```sql
SELECT
    submission_year,
    submission_month,
    submission_month_key,
    SUM(application_count) AS total_applications
FROM monthly
GROUP BY ALL
ORDER BY submission_month_key
```

**Result:** 48 rows.

First eight monthly results:

| Month | Applications |
|---|---:|
| January 2023 | 2,399 |
| February 2023 | 2,288 |
| March 2023 | 2,817 |
| April 2023 | 1,605 |
| May 2023 | 1,863 |
| June 2023 | 1,437 |
| July 2023 | 1,255 |
| August 2023 | 1,494 |

**Interpretation:** Application activity varies considerably from month to month. The first eight observed months show a peak in March 2023, followed by a decrease in April. The monthly aggregate helps identify changes in observed application activity across the available historical records.

**Limitation:** The source consists of periodic snapshots rather than a complete event log. These counts describe applications present in the observed data, not necessarily the number of applications newly submitted during each month.

### S02 — New applications versus renewals

**Business question:** How does activity differ between new applications and renewals?

**SQL query:**

```sql
SELECT
    submission_year,
    submission_month,
    submission_month_key,
    application_type,
    is_renewal,
    SUM(application_count) AS total_applications
FROM monthly
GROUP BY ALL
ORDER BY submission_month_key, is_renewal
```

**Result:** 88 rows.

Overall Silver totals:

| Application type | Records | Share |
|---|---:|---:|
| New | 24,657 | 35.8% |
| Renewal | 44,228 | 64.2% |
| **Total** | **68,885** | **100%** |

Examples from January to April 2023:

| Month | New | Renewal |
|---|---:|---:|
| January | 432 | 1,967 |
| February | 451 | 1,837 |
| March | 820 | 1,997 |
| April | 798 | 807 |

**Interpretation:** Renewal applications represent approximately 64.2% of the current Silver records, making them the larger application group. The monthly comparison also shows that the balance between new applications and renewals varies over time. This distinction helps characterize the composition of licensing activity.

**Limitation:** This comparison measures the composition of application records, not the percentage of businesses that renew their licenses. A business may have multiple applications, and a renewal is represented by a new application record.

### S03 — Top business categories

**Business question:** Which business categories generate the most applications?

**SQL query:**

```sql
SELECT
    business_category,
    SUM(application_count) AS total_applications
FROM category
GROUP BY business_category
ORDER BY total_applications DESC
LIMIT 15
```

**Result:** 15 rows.

Top eight categories:

| Business category | Applications |
|---|---:|
| Home Improvement Contractor | 17,184 |
| Tobacco Retail Dealer | 5,116 |
| Secondhand Dealer - General | 5,026 |
| Temporary Street Fair Vendor Permit | 4,055 |
| Sightseeing Guide | 3,819 |
| Tow Truck Driver | 3,729 |
| Electronics Store | 2,899 |
| Locksmith | 2,700 |

Home Improvement Contractor represents approximately 24.9% of the 68,885 Silver records.

**Interpretation:** Home Improvement Contractor is the largest category by application count, with a substantial lead over the other categories. Tobacco Retail Dealer and Secondhand Dealer - General follow. These results highlight which business categories account for the largest volumes of licensing applications in the observed dataset.

**Limitation:** The query counts applications, not distinct businesses. A single business may generate multiple application records.

### S04 — Geographic distribution by borough

**Business question:** How is application activity distributed across NYC boroughs?

**SQL query:**

```sql
SELECT
    borough,
    SUM(application_count) AS total_applications
FROM borough
GROUP BY borough
ORDER BY total_applications DESC
```

**Result:** 7 rows.

| Borough | Applications |
|---|---:|
| Unspecified | 25,385 |
| Queens | 11,693 |
| Brooklyn | 11,332 |
| Manhattan | 9,123 |
| Bronx | 5,266 |
| Outside NYC | 3,381 |
| Staten Island | 2,705 |

**Interpretation:** Unspecified borough is the largest group, representing approximately 36.9% of the records. Among the named NYC boroughs, Queens has the highest application count, closely followed by Brooklyn. The results also preserve records classified as Outside NYC rather than assigning them to a NYC borough.

**Limitation:** The large Unspecified group limits the completeness of geographic comparisons. Missing borough values are preserved as unspecified and are not redistributed across boroughs.

### S05 — Application statuses by license type

**Business question:** How do application statuses vary across license types?

**SQL query:**

```sql
SELECT
    COALESCE(NULLIF(TRIM(license_type), ''), 'Unspecified')
        AS license_type,
    status,
    SUM(application_count) AS total_applications
FROM category
GROUP BY ALL
ORDER BY license_type, total_applications DESC
```

**Result:** 21 rows.

The first eight results for the Individual license type:

| Status | Applications |
|---|---:|
| Approved | 16,185 |
| Closed | 2,850 |
| Denied | 1,350 |
| Additional Info Requested | 471 |
| Withdrawn | 170 |
| Submitted | 154 |
| FRU AIR Requested | 74 |
| Additional Info Received | 26 |

**Interpretation:** Approved is the most frequent status in the displayed Individual license-type results. Closed and Denied are also represented, along with statuses indicating that additional information was requested or received. Comparing these statuses across license types helps describe the current distribution of application outcomes.

**Limitation:** The dataset provides the current observed status, not a complete history of status transitions. In particular, Closed must not automatically be interpreted as Approved.

### S06 — Processing time by business category

**Business question:** How does application processing time vary across business categories?

**SQL query:**

```sql
SELECT
    business_category,
    SUM(completed_applications) AS completed_applications,
    ROUND(
        SUM(avg_processing_days * completed_applications)
        / NULLIF(SUM(completed_applications), 0),
        2
    ) AS weighted_avg_processing_days,
    MIN(min_processing_days) AS minimum_processing_days,
    MAX(max_processing_days) AS maximum_processing_days
FROM processing_time
GROUP BY business_category
ORDER BY weighted_avg_processing_days DESC
```

**Result:** 48 rows.

Top eight categories by weighted average processing time:

| Business category | Weighted average (days) | Completed applications |
|---|---:|---:|
| Specialized Vending License - MFV | 187.33 | 15 |
| General Vendor Distributor | 61.23 | 13 |
| Pedicab Business | 60.99 | 370 |
| Tow Truck Company | 54.47 | 364 |
| Industrial Laundry | 47.17 | 48 |
| Games of Chance - Raffle with Net Proceeds Over $30,000 | 47.12 | 26 |
| Games of Chance - Raffle with Net Proceeds Under $30,000 | 45.68 | 25 |
| Car Wash | 45.55 | 249 |

**Interpretation:** Specialized Vending License - MFV has the highest weighted average processing time among the displayed categories, at 187.33 days. However, this result is based on only 15 completed applications. Categories with larger completed-application counts, such as Pedicab Business and Tow Truck Company, provide a broader base for comparison. The weighted average accounts for the number of completed applications represented by each aggregate row.

**Limitation:** Processing time is calculated only for records with valid submission and closing dates. Categories with small sample sizes may have averages strongly affected by a few applications. These results do not establish the cause of processing delays.

## 3. Output files

The six queries export the following files:

| Scenario | Output |
|---|---|
| S01 | `outputs/analysis/S01_monthly_trends.csv` |
| S02 | `outputs/analysis/S02_new_vs_renewals.csv` |
| S03 | `outputs/analysis/S03_top_business_categories.csv` |
| S04 | `outputs/analysis/S04_borough_distribution.csv` |
| S05 | `outputs/analysis/S05_status_by_license_type.csv` |
| S06 | `outputs/analysis/S06_processing_time_by_category.csv` |

The corresponding visualizations are generated by `scripts/plot_analysis.py` and stored in `outputs/visualizations/`.

## 4. Interpretation notes

The results must be interpreted in the context of the source dataset:

- The input consists of periodic snapshots, not a complete application event history.
- Application counts must not be interpreted as counts of distinct businesses.
- Missing borough values remain Unspecified.
- Current application statuses do not provide a complete status-transition history.
- Processing-time statistics exclude records without valid date pairs and should be considered alongside their sample sizes.

S07 (schema evolution) and S08 (correction using MERGE and time travel) are documented separately as lakehouse functionality demonstrations, not as business analysis queries.