import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from components.api_client import check_health, get_snapshot

# -----------------------------------------------------------------------
# PAGE TITLE
# -----------------------------------------------------------------------
st.title("Data Quality & System Health")
st.caption("Pipeline status, backend health, and statistical anomaly detection.")

# -----------------------------------------------------------------------
# CACHED DATA LOADER
# -----------------------------------------------------------------------
@st.cache_data(ttl=1200)
def load_snapshot():
    return get_snapshot()

# -----------------------------------------------------------------------
# SECTION 1 — BACKEND HEALTH CHECK
# -----------------------------------------------------------------------
st.subheader("🖥️ Backend Status")

col_h1, col_h2, col_h3 = st.columns(3)

is_healthy = check_health()

with col_h1:
    if is_healthy:
        st.success("✅ Backend Online")
    else:
        st.error("❌ Backend Unreachable — showing cached/mock data")

with col_h2:
    st.metric(
        label="Data Mode",
        value="Mock" if not is_healthy else "Live",
    )

with col_h3:
    st.metric(
        label="Pipeline Interval",
        value="Every 20 min",
    )

# -----------------------------------------------------------------------
# SECTION 2 — PIPELINE INFO
# -----------------------------------------------------------------------
st.markdown("---")
st.subheader("⚙️ Pipeline Information")

# In mock mode we show placeholder values.
# When real backend is connected these would come from a /health/ready response.
col_p1, col_p2, col_p3, col_p4 = st.columns(4)

col_p1.metric("Data Source",      "Open-Meteo API")
col_p2.metric("Ingestion Tool",   "Prefect")
col_p3.metric("Database",         "PostgreSQL (Supabase)")
col_p4.metric("Stream Broker",    "Kafka (Redpanda)")

st.info(
    "Last pipeline run time will appear here once the backend URL is connected. "
    "Currently running in mock mode — set USE_MOCK = False in components/api_client.py "
    "when the backend is deployed."
)

# -----------------------------------------------------------------------
# SECTION 3 — Z-SCORE ANOMALY DETECTION
# -----------------------------------------------------------------------
st.markdown("---")
st.subheader("🔬 Detected Anomalies")
st.info(
    "Anomaly detection uses Z-score analysis. "
    "A Z-score measures how far a city's value is from the group average. "
    "Z > 2.0 is flagged as a potential anomaly."
)

# Load snapshot and compute Z-scores across all cities
data    = load_snapshot()
df      = pd.DataFrame(data)

# Variables to check for anomalies
check_vars = {
    "temperature_c":    "Temperature (°C)",
    "humidity_pct":     "Humidity (%)",
    "wind_speed_kmh":   "Wind Speed (km/h)",
    "pressure_hpa":     "Pressure (hPa)",
    "precipitation_mm": "Precipitation (mm)",
}

Z_THRESHOLD = 2.0   # standard cutoff for anomaly flagging

anomaly_rows = []

for col, label in check_vars.items():
    if col not in df.columns:
        continue

    series = df[col].astype(float)

    # Z-score = (value - mean) / std
    mean = series.mean()
    std  = series.std()

    # If all cities have the same value, std = 0 — skip to avoid division by zero
    if std == 0:
        continue

    z_scores = (series - mean) / std

    for idx, z in enumerate(z_scores):
        abs_z = abs(z)
        if abs_z >= Z_THRESHOLD:
            # Severity bands
            if abs_z >= 3.0:
                severity = "HIGH"
            elif abs_z >= 2.5:
                severity = "MEDIUM"
            else:
                severity = "LOW"

            anomaly_rows.append({
                "City":       df.loc[idx, "location_name"],
                "Variable":   label,
                "Value":      round(series.iloc[idx], 2),
                "Mean":       round(mean, 2),
                "Z-Score":    round(z, 2),
                "Severity":   severity,
            })

df_anomalies = pd.DataFrame(anomaly_rows)

# -----------------------------------------------------------------------
# ANOMALY SUMMARY METRICS
# -----------------------------------------------------------------------
n_total  = len(df_anomalies)
n_high   = len(df_anomalies[df_anomalies["Severity"] == "HIGH"])   if n_total > 0 else 0
n_medium = len(df_anomalies[df_anomalies["Severity"] == "MEDIUM"]) if n_total > 0 else 0
n_low    = len(df_anomalies[df_anomalies["Severity"] == "LOW"])    if n_total > 0 else 0

am1, am2, am3, am4 = st.columns(4)
am1.metric("Total Anomalies", n_total)
am2.metric("High (Z > 3.0)",  n_high)
am3.metric("Medium (Z > 2.5)", n_medium)
am4.metric("Low (Z > 2.0)",   n_low)

# -----------------------------------------------------------------------
# ANOMALY TABLE
# -----------------------------------------------------------------------
if df_anomalies.empty:
    st.success(
        "No anomalies detected across all cities and variables. "
        "All Z-scores are within the normal range (below 2.0)."
    )
    st.caption(
        "With only 2 cities in mock data, Z-score detection needs at least "
        "3+ cities with variation to flag anomalies. Add more cities to mock "
        "data or connect the real backend to see this table populate."
    )
else:
    # Sort: highest absolute Z-score first
    df_anomalies["Abs Z"] = df_anomalies["Z-Score"].abs()
    df_anomalies = df_anomalies.sort_values("Abs Z", ascending=False).drop(
        columns=["Abs Z"]
    ).reset_index(drop=True)

    st.dataframe(df_anomalies, use_container_width=True, hide_index=True)

# -----------------------------------------------------------------------
# SECTION 4 — ANOMALY BAR CHART (count per city)
# -----------------------------------------------------------------------
st.markdown("---")
st.subheader("📊 Anomaly Count per City")

if df_anomalies.empty:
    st.info("No anomalies to chart. Chart will populate when anomalies are detected.")
else:
    city_counts = (
        df_anomalies.groupby("City")
        .size()
        .reset_index(name="Anomaly Count")
        .sort_values("Anomaly Count", ascending=False)
    )

    fig_bar = px.bar(
        city_counts,
        x="City",
        y="Anomaly Count",
        text="Anomaly Count",
        color="Anomaly Count",
        color_continuous_scale="OrRd",
        template="plotly_white",
        title="Number of Anomalous Variables per City",
    )

    fig_bar.update_traces(
        textposition="outside",
    )

    fig_bar.update_layout(
        coloraxis_showscale=False,
        height=380,
        margin=dict(t=40, b=20),
    )

    st.plotly_chart(fig_bar, use_container_width=True)

# -----------------------------------------------------------------------
# SECTION 5 — RAW SNAPSHOT TABLE (data completeness check)
# -----------------------------------------------------------------------
st.markdown("---")
st.subheader("🗂️ Raw Snapshot — Completeness Check")
st.caption(
    "Inspect the raw data for missing values, nulls, or unexpected zeros."
)

# Highlight missing values in red
def highlight_nulls(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "background-color: #fecaca"
    return ""

st.dataframe(
    df.style.map(highlight_nulls),
    use_container_width=True,
    hide_index=True,
)

# Missing value summary
missing = df.isnull().sum()
missing = missing[missing > 0]

if missing.empty:
    st.success("No missing values found in the current snapshot.")
else:
    st.warning("Missing values detected:")
    st.dataframe(
        missing.reset_index().rename(
            columns={"index": "Column", 0: "Missing Count"}
        ),
        use_container_width=True,
        hide_index=True,
    )

# -----------------------------------------------------------------------
# FOOTER
# -----------------------------------------------------------------------
st.markdown("---")
st.caption(
    "Data Quality page  |  Group 101  |  AI620 — Fundamentals of Data Engineering  |  LUMS"
)