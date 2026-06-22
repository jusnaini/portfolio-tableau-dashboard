# Logistics Delivery Dashboard

Interactive dashboard for logistics delivery performance analytics. Built as a Streamlit web app with Tableau-ready CSV exports.

## Problem

Operations managers need real-time visibility into delivery performance across depots and regions. Raw data is hard to interpret — dashboards provide at-a-glance KPIs, trends, and drill-downs that drive operational decisions.

## Dashboard Pages

### 1. Overview
- **KPI cards** — total deliveries, on-time count, late count, on-time rate
- **On-time rate by region** — bar chart comparing regional performance
- **Late band distribution** — breakdown of how late deliveries are (1-3 days, 4-7 days, over 7 days)
- **Daily delivery volume** — time series of daily delivery counts

### 2. Depot Analysis
- **Monthly on-time rate by depot** — trend lines comparing depot performance over time
- **Total deliveries by depot** — volume comparison
- **Average on-time rate by depot** — quality comparison (best to worst)

### 3. Late Band Breakdown
- **Late band by region** — stacked view of on-time vs late bands per region
- **Late band by depot** — top 10 depots by late band distribution
- **Distribution summary** — aggregate table

### Interactive Filters (Sidebar)
- **Region** — drill down to a specific region
- **Depot** — drill down to a specific depot
- **Month** — focus on specific time periods

## Quick Start

```bash
# Prerequisites: PostgreSQL running with data from Project 2
# docker compose -f ../data-pipeline/docker-compose.yml up -d

# 1. Install
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Export data from PostgreSQL
python src/export_data.py

# 3. Launch dashboard
streamlit run src/dashboard.py
```

## Tableau Version

The `exports/` folder contains three CSV files ready for Tableau:

| File | Rows | Description |
|------|------|-------------|
| `delivery_performance.csv` | ~1000 | Every delivery with dimensions (depot, region, late_band, year_month) |
| `depot_monthly.csv` | ~68 | Monthly depot aggregates (total, on-time, late, rate) |
| `late_band_distribution.csv` | ~52 | Late band counts by region and depot |

To build the same dashboard in Tableau:
1. Connect to the CSVs in `exports/`
2. Create sheet: KPI cards (total, on-time, late)
3. Create sheet: On-time rate by region (bar chart)
4. Create sheet: Daily volume (line chart)
5. Create sheet: Late band distribution (stacked bar)
6. Create dashboard with region/depot filters as slicers
7. Apply formatting and publish

SQL views for direct database connection are provided in `sql/dashboard_views.sql`.

## Project Structure

```
tableau-dashboard/
├── src/
│   ├── dashboard.py          # Streamlit dashboard app
│   └── export_data.py        # Export PostgreSQL → CSVs
├── exports/
│   ├── delivery_performance.csv
│   ├── depot_monthly.csv
│   └── late_band_distribution.csv
├── sql/
│   └── dashboard_views.sql   # SQL views for direct BI tool connection
├── requirements.txt
└── README.md
```

## What This Demonstrates

- **Dashboard design** — KPI cards, bar charts, line charts, interactive filters
- **Streamlit** — rapid dashboard development with Python
- **SQL** — aggregate queries, CASE expressions, date truncation
- **Data preparation** — exporting from OLTP to analytics-optimized CSVs
- **Tableau-ready** — clean data exports with documented dimensions and measures
- **Interactivity** — region/depot/month filters for drill-down analysis
