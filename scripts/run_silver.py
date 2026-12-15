
"""Run the incremental Silver pipeline."""

from lakehouse.transformations.silver import run_silver_pipeline


def main() -> None:
    print("=" * 60)
    print("NYC LICENSE APPLICATIONS — SILVER PIPELINE")
    print("=" * 60)

    results = run_silver_pipeline()

    if not results:
        print("\nNo new batches to process.")
        return

    print("\n" + "=" * 60)
    print("PIPELINE SUMMARY")
    print("=" * 60)

    total_source = 0
    total_accepted = 0
    total_quarantined = 0
    total_inserted = 0
    total_updated = 0

    for result in results:
        print(f"\nBatch: {result['batch_id']}")
        print(f"  Source rows:      {result['source_rows']:,}")
        print(f"  Accepted rows:    {result['accepted_rows']:,}")
        print(f"  Quarantined rows: {result['quarantined_rows']:,}")
        print(f"  Operation:        {result['operation']}")
        print(f"  Inserted:         {result['inserted']:,}")
        print(f"  Updated:          {result['updated']:,}")

        total_source += result["source_rows"]
        total_accepted += result["accepted_rows"]
        total_quarantined += result["quarantined_rows"]
        total_inserted += result["inserted"]
        total_updated += result["updated"]

    print("\nTOTALS")
    print(f"  Source:      {total_source:,}")
    print(f"  Accepted:    {total_accepted:,}")
    print(f"  Quarantined: {total_quarantined:,}")
    print(f"  Inserted:    {total_inserted:,}")
    print(f"  Updated:     {total_updated:,}")


if __name__ == "__main__":
    main()
