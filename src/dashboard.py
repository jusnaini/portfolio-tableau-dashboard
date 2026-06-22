import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Logistics Delivery Dashboard",
    page_icon="📦",
    layout="wide",
)

DATA_DIR = Path(__file__).resolve().parent.parent / "exports"


@st.cache_data
def load_data(name: str) -> pd.DataFrame:
    path = DATA_DIR / name
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if "actual_delivery_date" in df.columns:
        df["actual_delivery_date"] = pd.to_datetime(df["actual_delivery_date"])
    if "order_date" in df.columns:
        df["order_date"] = pd.to_datetime(df["order_date"])
    if "promised_date" in df.columns:
        df["promised_date"] = pd.to_datetime(df["promised_date"])
    return df


deliveries = load_data("delivery_performance.csv")
depot_monthly = load_data("depot_monthly.csv")
late_bands = load_data("late_band_distribution.csv")

# ─── Sidebar ───────────────────────────────────────────────────
st.sidebar.title("📦 Logistics Dashboard")
st.sidebar.markdown("---")

if not deliveries.empty:
    all_regions = ["All"] + sorted(deliveries["region"].dropna().unique().tolist())
    selected_region = st.sidebar.selectbox("Region", all_regions)
    if selected_region != "All":
        deliveries = deliveries[deliveries["region"] == selected_region]
        depot_monthly = depot_monthly[depot_monthly["region"] == selected_region]

    all_depots = ["All"] + sorted(deliveries["depot_name"].dropna().unique().tolist())
    selected_depot = st.sidebar.selectbox("Depot", all_depots)
    if selected_depot != "All":
        deliveries = deliveries[deliveries["depot_name"] == selected_depot]

    if "year_month" in deliveries.columns and not deliveries.empty:
        all_months = sorted(deliveries["year_month"].dropna().unique().tolist())
        selected_months = st.sidebar.multiselect("Months", all_months, default=all_months[-3:])
        if selected_months:
            deliveries = deliveries[deliveries["year_month"].isin(selected_months)]

page = st.sidebar.radio("Page", ["Overview", "Depot Analysis", "Late Band Breakdown"])

# ─── Main Content ──────────────────────────────────────────────

if deliveries.empty:
    st.warning("No data available. Run `src/export_data.py` first.")
    st.stop()

if page == "Overview":
    st.title("Delivery Performance Overview")

    col1, col2, col3, col4 = st.columns(4)
    total = len(deliveries)
    on_time = deliveries["on_time_status"].value_counts().get("On Time", 0)
    late = deliveries["on_time_status"].value_counts().get("Late", 0)
    on_time_rate = round(on_time / total * 100, 1) if total > 0 else 0

    col1.metric("Total Deliveries", f"{total:,}")
    col2.metric("On Time", f"{on_time:,}", delta=f"{on_time_rate}%")
    col3.metric("Late", f"{late:,}")
    col4.metric("On-Time Rate", f"{on_time_rate}%")

    st.markdown("---")

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("On-Time Rate by Region")
        region_rate = (
            deliveries.groupby("region")["on_time_status"]
            .apply(lambda x: (x == "On Time").mean() * 100)
            .reset_index(name="rate")
        )
        st.bar_chart(region_rate.set_index("region"), y="rate", color="#4CAF50")

    with col_b:
        st.subheader("Late Band Distribution")
        band_counts = deliveries["late_band"].value_counts()
        st.bar_chart(band_counts, color="#FF5722")

    st.markdown("---")
    st.subheader("Daily Delivery Volume")
    daily = deliveries.groupby("actual_delivery_date").size().reset_index(name="count")
    st.line_chart(daily.set_index("actual_delivery_date"), y="count")

elif page == "Depot Analysis":
    st.title("Depot Performance Analysis")

    if not depot_monthly.empty:
        st.subheader("Monthly On-Time Rate by Depot")

        pivot = depot_monthly.pivot_table(
            index="year_month",
            columns="depot_name",
            values="on_time_rate_pct",
            aggfunc="mean",
        )
        st.line_chart(pivot)

        st.markdown("---")
        st.subheader("Depot Comparison")
        col_a, col_b = st.columns(2)

        with col_a:
            total_by_depot = (
                depot_monthly.groupby("depot_name")["total_deliveries"]
                .sum()
                .sort_values(ascending=False)
            )
            st.bar_chart(total_by_depot)

        with col_b:
            avg_rate = (
                depot_monthly.groupby("depot_name")["on_time_rate_pct"]
                .mean()
                .sort_values()
            )
            st.bar_chart(avg_rate)

    st.markdown("---")
    st.subheader("Raw Data")
    st.dataframe(depot_monthly, use_container_width=True)

else:
    st.title("Late Band Breakdown")

    if not late_bands.empty:
        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("Late Band by Region")
            band_region = late_bands.pivot_table(
                index="region",
                columns="late_band",
                values="delivery_count",
                aggfunc="sum",
                fill_value=0,
            )
            st.bar_chart(band_region)

        with col_b:
            st.subheader("Late Band by Depot")
            depot_late = late_bands.groupby(["depot_name", "late_band"])["delivery_count"].sum().reset_index()
            top_depots = depot_late.groupby("depot_name")["delivery_count"].sum().nlargest(10).index
            depot_late = depot_late[depot_late["depot_name"].isin(top_depots)]
            pivot_depot = depot_late.pivot_table(
                index="depot_name",
                columns="late_band",
                values="delivery_count",
                aggfunc="sum",
                fill_value=0,
            )
            st.bar_chart(pivot_depot)

        st.markdown("---")
        st.subheader("Distribution Summary")
        band_summary = late_bands.groupby("late_band")["delivery_count"].sum().reset_index()
        st.dataframe(band_summary, use_container_width=True)
