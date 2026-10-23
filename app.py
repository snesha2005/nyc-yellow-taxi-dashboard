
import streamlit as st
import pandas as pd
from pathlib import Path
from hadoop_results import load_hadoop_results

st.set_page_config(
    page_title="NYC Taxi Dashboard",
    page_icon="🚕",
    layout="wide"
)

st.title("🚕 NYC Yellow Taxi Dashboard")
st.write("Explore taxi trips, fares, and passenger demand.")

st.header("Hadoop MapReduce Results")

hadoop_results = load_hadoop_results()

if hadoop_results:
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Hadoop Valid Trips",
            f"{int(hadoop_results['Valid trips']):,}"
        )

        st.metric(
            "Average Distance",
            f"{float(hadoop_results['Average distance (miles)']):.2f} miles"
        )

    with col2:
        st.metric(
            "Average Fare",
            f"${float(hadoop_results['Average fare ($)']):.2f}"
        )

        st.metric(
            "Average Total Charge",
            f"${float(hadoop_results['Average total charge ($)']):.2f}"
        )
else:
    st.warning(
        "Hadoop results are not available yet. Run the Hadoop MapReduce job first."
    )

# Load dataset
file_path = (
    Path(__file__).resolve().parent
    / "output"
    / "taxi_cleaned.parquet"
)

if not file_path.exists():
    st.error("Taxi dataset not found. Please check the output folder.")
    st.stop()

@st.cache_data
def load_data(path):
    data = pd.read_parquet(path)

    date_col = next(
        (c for c in [
            "tpep_pickup_datetime",
            "lpep_pickup_datetime",
            "pickup_datetime"
        ] if c in data.columns),
        None
    )

    if date_col:
        data[date_col] = pd.to_datetime(
            data[date_col], errors="coerce"
        )

    return data, date_col

df, date_col = load_data(str(file_path))

if df.empty:
    st.warning("No taxi records found.")
    st.stop()

# Date filter
st.sidebar.header("Dashboard Filters")

filtered = df.copy()

if date_col and df[date_col].notna().any():
    min_date = df[date_col].min().date()
    max_date = df[date_col].max().date()

    dates = st.sidebar.date_input(
        "Choose trip dates",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if len(dates) == 2:
        filtered = filtered[
            filtered[date_col].dt.date.between(
                dates[0], dates[1]
            )
        ]

# Fare and distance columns
for col in ["trip_distance", "total_amount", "fare_amount"]:
    if col in filtered.columns:
        filtered[col] = pd.to_numeric(
            filtered[col], errors="coerce"
        )

if filtered.empty:
    st.warning("No trips found for these dates.")
    st.stop()

# Summary cards
a, b, c = st.columns(3)

a.metric("Total Trips", f"{len(filtered):,}")

if "trip_distance" in filtered.columns:
    avg_distance = filtered["trip_distance"].mean()
    b.metric(
        "Average Distance",
        f"{avg_distance:.2f} miles"
        if pd.notna(avg_distance) else "N/A"
    )
else:
    b.metric("Average Distance", "N/A")

fare_col = next(
    (x for x in ["total_amount", "fare_amount"]
     if x in filtered.columns),
    None
)

if fare_col:
    avg_fare = filtered[fare_col].mean()
    c.metric(
        "Average Fare" if fare_col == "fare_amount"
        else "Average Total Charge",
        f"${avg_fare:.2f}" if pd.notna(avg_fare) else "N/A"
    )
else:
    c.metric("Average Fare", "N/A")

st.divider()

# Fare analysis
left, right = st.columns(2)

with left:
    st.subheader("Trip Distance")
    if "trip_distance" in filtered.columns:
        distances = filtered["trip_distance"].dropna()
        distances = distances[
            (distances > 0) & (distances <= 20)
        ]
        st.bar_chart(distances.value_counts().sort_index())
    else:
        st.info("Distance data is unavailable.")

with right:
    st.subheader("Fare Analysis")
    if fare_col:
        fares = filtered[fare_col].dropna()
        fares = fares[fares > 0]
        st.histogram if False else None
        st.bar_chart(
            fares.clip(upper=150).round(-1)
            .value_counts().sort_index()
        )
        st.caption("Fare distribution, grouped by rounded amount.")
    else:
        st.info("Fare data is unavailable.")

st.divider()

# Peak demand
st.subheader("Busiest Pickup Hours")

if date_col:
    hours = filtered[date_col].dropna().dt.hour
    hourly_trips = hours.value_counts().reindex(
        range(24), fill_value=0
    ).sort_index()

    st.bar_chart(hourly_trips)

    if hourly_trips.max() > 0:
        st.success(
            f"Busiest hour: {hourly_trips.idxmax():02d}:00 "
            f"({hourly_trips.max():,} trips)"
        )
else:
    st.info("Pickup time is unavailable.")

# Payment methods
st.subheader("Payment Methods")

if "payment_type" in filtered.columns:
    payments = filtered["payment_type"].map({
        1: "Credit Card",
        2: "Cash",
        3: "No Charge",
        4: "Dispute",
        5: "Unknown",
        6: "Voided Trip"
    }).fillna("Other")

    st.bar_chart(payments.value_counts())
else:
    st.info("Payment method data is unavailable.")

# Data preview and download
st.subheader("Trip Records")
st.dataframe(filtered.head(100), use_container_width=True)

st.download_button(
    "Download Filtered Data (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="taxi_trips.csv",
    mime="text/csv"
)

