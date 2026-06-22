import csv
import os
from pathlib import Path
from datetime import datetime

import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "logistics",
    "user": "pipeline_user",
    "password": "pipeline_pass",
}

EXPORT_DIR = Path(__file__).resolve().parent.parent / "exports"


def query(sql: str) -> list[dict]:
    with psycopg2.connect(**DB_CONFIG) as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql)
            return cur.fetchall()


def export_csv(rows: list[dict], filename: str):
    if not rows:
        print(f"  No data for {filename}")
        return
    path = EXPORT_DIR / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"  Exported {len(rows)} rows to {filename}")


def main():
    print("Exporting dashboard datasets...")

    queries = {
        "delivery_performance.csv": """
            SELECT
                d.delivery_id, d.order_id, d.customer_id,
                d.depot_name, d.region,
                d.order_date, d.promised_date, d.actual_delivery_date,
                d.status,
                CASE WHEN d.on_time THEN 'On Time' ELSE 'Late' END AS on_time_status,
                COALESCE(d.days_late, 0) AS days_late,
                CASE
                    WHEN d.on_time THEN 'On Time'
                    WHEN d.days_late <= 3 THEN '1-3 Days Late'
                    WHEN d.days_late <= 7 THEN '4-7 Days Late'
                    ELSE 'Over 7 Days Late'
                END AS late_band,
                TO_CHAR(d.actual_delivery_date, 'YYYY-MM') AS year_month
            FROM processed.delivery_metrics d
            WHERE d.actual_delivery_date IS NOT NULL
            ORDER BY d.actual_delivery_date
        """,
        "depot_monthly.csv": """
            SELECT
                depot_name, region,
                TO_CHAR(actual_delivery_date, 'YYYY-MM') AS year_month,
                COUNT(*) AS total_deliveries,
                COUNT(CASE WHEN on_time THEN 1 END) AS on_time,
                COUNT(CASE WHEN NOT on_time THEN 1 END) AS late,
                ROUND(100.0 * COUNT(CASE WHEN on_time THEN 1 END)
                      / NULLIF(COUNT(*) FILTER (WHERE on_time IS NOT NULL), 0), 1) AS on_time_rate_pct
            FROM processed.delivery_metrics
            WHERE actual_delivery_date IS NOT NULL
            GROUP BY 1, 2, 3
            ORDER BY year_month, region, depot_name
        """,
        "late_band_distribution.csv": """
            SELECT
                region, depot_name, late_band, COUNT(*) AS delivery_count
            FROM (
                SELECT
                    region, depot_name,
                    CASE
                        WHEN on_time THEN 'On Time'
                        WHEN days_late <= 3 THEN '1-3 Days Late'
                        WHEN days_late <= 7 THEN '4-7 Days Late'
                        ELSE 'Over 7 Days Late'
                    END AS late_band
                FROM processed.delivery_metrics
                WHERE actual_delivery_date IS NOT NULL AND on_time IS NOT NULL
            ) sub
            GROUP BY 1, 2, 3
            ORDER BY region, depot_name, late_band
        """,
    }

    for filename, sql in queries.items():
        rows = query(sql)
        export_csv(rows, filename)

    print(f"\nAll exports saved to {EXPORT_DIR}")


if __name__ == "__main__":
    main()
