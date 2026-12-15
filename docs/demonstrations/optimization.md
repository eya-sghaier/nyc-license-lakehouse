# Delta Lake Optimization: Compaction and Z-Ordering

## 1. Objective

Demonstrate how Delta Lake optimization can reduce the number of data files through compaction and Z-Ordering while preserving the table's records.

The demonstration measures file counts before and after optimization. It does not claim a query-performance improvement.

## 2. Test isolation

The demonstration uses dedicated Delta tables containing synthetic records. Production Bronze, Silver and Gold tables are not modified.

Two optimization operations are tested:

- Compaction on a table containing many small files.
- Z-Ordering on a table containing records with multiple categories and identifiers.

## 3. Compaction procedure

1. Create a Delta table through 20 individual one-row appends.
2. Count the resulting data files.
3. Run compaction with a target file size of 1 MiB.
4. Count the files again.
5. Verify that all records are preserved.

### Verified compaction results

| Metric | Before | After |
|---|---:|---:|
| Data files | 20 | 1 |
| Records | 20 | 20 |

The operation removed 20 files and added one compacted file.

This represents a 95% reduction in the number of files.

## 4. Z-Ordering procedure

1. Append 10 additional small files.
2. Verify the number of files before Z-Ordering.
3. Apply Z-Ordering on `category` and `record_id`, with a target file size of 1 MiB.
4. Count the files after optimization.
5. Verify that all records are preserved.

### Verified Z-Ordering results

| Metric | Before | After |
|---|---:|---:|
| Data files | 11 | 1 |
| Records | 30 | 30 |

The operation removed 11 files and added one optimized file.

This represents a reduction of approximately 90.9% in the number of files.

## 5. Interpretation

Compaction combines multiple small data files into fewer, larger files. This reduces file fragmentation and the overhead associated with reading many small files.

Z-Ordering reorganizes data according to the selected columns. It can help data skipping for queries filtering on those columns, depending on the data and query patterns.

Both operations preserved the record counts in this demonstration.

## 6. Limitations

- The tests use small synthetic datasets.
- File-count reduction is measured; query execution time and read performance were not benchmarked.
- The results do not establish a performance improvement for the production dataset.
- The effectiveness of Z-Ordering depends on the data distribution and query filters.

## 7. Implementation

Script: `scripts/demo_optimization.py`

The script creates isolated Delta tables, generates small files, performs compaction and Z-Ordering, and checks file counts and record preservation.