
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt


INPUT_DIR = Path("outputs/analysis")
OUTPUT_DIR = Path("outputs/visualizations")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def read_csv(filename):
    with (INPUT_DIR / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))


def save_chart(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=180, bbox_inches="tight")
    plt.close()
    print(f"Created: {OUTPUT_DIR / filename}")


def plot_monthly_trends():
    rows = read_csv("S01_monthly_trends.csv")
    labels = [r["submission_month_key"] for r in rows]
    values = [int(r["total_applications"]) for r in rows]

    plt.figure(figsize=(13, 5))
    plt.plot(labels, values, marker="o", linewidth=1.8)
    plt.title("Monthly License Application Trends")
    plt.xlabel("Submission month")
    plt.ylabel("Number of applications")
    plt.xticks(rotation=60, ha="right")
    plt.grid(axis="y", alpha=0.3)
    save_chart("S01_monthly_trends.png")


def plot_new_vs_renewals():
    rows = read_csv("S02_new_vs_renewals.csv")
    months = sorted(set(r["submission_month_key"] for r in rows))
    types = sorted(set(r["application_type"] for r in rows))

    values = {
        t: {
            r["submission_month_key"]: int(r["total_applications"])
            for r in rows if r["application_type"] == t
        }
        for t in types
    }

    positions = list(range(len(months)))
    width = 0.38

    plt.figure(figsize=(14, 5))

    for i, application_type in enumerate(types):
        offset = (i - (len(types) - 1) / 2) * width
        heights = [values[application_type].get(m, 0) for m in months]
        plt.bar(
            [p + offset for p in positions],
            heights,
            width=width,
            label=application_type,
        )

    plt.title("New Applications vs Renewals by Month")
    plt.xlabel("Submission month")
    plt.ylabel("Number of applications")
    plt.xticks(positions, months, rotation=60, ha="right")
    plt.legend()
    save_chart("S02_new_vs_renewals.png")


def plot_top_categories():
    rows = read_csv("S03_top_business_categories.csv")
    rows.reverse()

    labels = [r["business_category"] for r in rows]
    values = [int(r["total_applications"]) for r in rows]

    plt.figure(figsize=(11, 7))
    plt.barh(labels, values)
    plt.title("Top 15 Business Categories by Applications")
    plt.xlabel("Number of applications")
    save_chart("S03_top_business_categories.png")


def plot_borough_distribution():
    rows = read_csv("S04_borough_distribution.csv")
    rows.reverse()

    labels = [r["borough"] for r in rows]
    values = [int(r["total_applications"]) for r in rows]

    plt.figure(figsize=(10, 5))
    plt.barh(labels, values)
    plt.title("Application Distribution by Borough")
    plt.xlabel("Number of applications")
    save_chart("S04_borough_distribution.png")


def plot_status_by_license_type():
    rows = read_csv("S05_status_by_license_type.csv")
    license_types = sorted(set(r["license_type"] for r in rows))
    statuses = sorted(set(r["status"] for r in rows))

    values = {
        license_type: {
            r["status"]: int(r["total_applications"])
            for r in rows if r["license_type"] == license_type
        }
        for license_type in license_types
    }

    positions = list(range(len(license_types)))
    bottom = [0] * len(license_types)

    plt.figure(figsize=(12, 6))

    for status in statuses:
        heights = [values[t].get(status, 0) for t in license_types]
        plt.bar(positions, heights, bottom=bottom, label=status)
        bottom = [a + b for a, b in zip(bottom, heights)]

    plt.title("Application Status Distribution by License Type")
    plt.xlabel("License type")
    plt.ylabel("Number of applications")
    plt.xticks(positions, license_types)
    plt.legend(
        title="Current status",
        bbox_to_anchor=(1.02, 1),
        loc="upper left",
    )
    save_chart("S05_status_by_license_type.png")


def plot_processing_time():
    rows = read_csv("S06_processing_time_by_category.csv")
    rows.sort(
        key=lambda r: float(r["weighted_avg_processing_days"]),
        reverse=True,
    )
    rows = rows[:15]
    rows.reverse()

    labels = [r["business_category"] for r in rows]
    values = [
        float(r["weighted_avg_processing_days"])
        for r in rows
    ]

    plt.figure(figsize=(12, 7))
    plt.barh(labels, values)
    plt.title("Average Processing Time by Business Category")
    plt.xlabel("Weighted average processing days")
    save_chart("S06_processing_time_by_category.png")


def main():
    plot_monthly_trends()
    plot_new_vs_renewals()
    plot_top_categories()
    plot_borough_distribution()
    plot_status_by_license_type()
    plot_processing_time()

    print("\nAll six visualizations generated.")


if __name__ == "__main__":
    main()
