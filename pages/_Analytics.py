import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from components.api_client import get_aggregates, get_snapshot
from components.charts import temperature_line_chart, humidity_bar_chart, correlation_heatmap

# -----------------------------------------------------------------------
# PAGE TITLE
# -----------------------------------------------------------------------
st.title("Weather Analytics")
st.caption("Historical trends and statistical summaries across 24 hours and 7 days.")

# -----------------------------------------------------------------------
# READ CITY FROM SESSION STATE (set by sidebar in app.py)
# -----------------------------------------------------------------------
city_id   = st.session_state.get("city_id",   0)
city_name = st.session_state.get("city_name", "Karachi")

st.subheader(f"📍 Analysing: {city_name}")

# -----------------------------------------------------------------------
# TIME WINDOW SELECTOR
# -----------------------------------------------------------------------
window = st.radio(
    "Time Window",
    options=["24h", "7d"],
    horizontal=True,
)

st.markdown("---")

# -----------------------------------------------------------------------
# CACHED DATA LOADERS
# -----------------------------------------------------------------------
@st.cache_data(ttl=1200)
def load_agg(cid, w):
    return get_aggregates(cid, w)

@st.cache_data(ttl=1200)
def load_snapshot():
    return get_snapshot()

agg      = load_agg(city_id, window)
snapshot = load_snapshot()
df_snap  = pd.DataFrame(snapshot)

# -----------------------------------------------------------------------
# MOCK TREND DATA
# Because get_aggregates() returns [] in mock mode, we generate
# realistic fake time-series so every chart renders during development.
# When USE_MOCK = False this block is skipped and real data is used.
# -----------------------------------------------------------------------
def make_mock_trend(window, city_name):
    """Return a small DataFrame that looks like a time-series aggregate."""
    if window == "24h":
        periods = 24
        freq    = "h"
    else:
        periods = 7
        freq    = "D"

    dates = pd.date_range(end=pd.Timestamp.now(), periods=periods, freq=freq)

    rng = np.random.default_rng(seed=city_id)   # same seed = same shape each run

    df = pd.DataFrame({
        "date":           dates,
        "temperature_c":  rng.normal(loc=34, scale=3,  size=periods).round(1),
        "humidity_pct":   rng.normal(loc=60, scale=8,  size=periods).clip(0, 100).round(1),
        "wind_speed_kmh": rng.normal(loc=14, scale=4,  size=periods).clip(0).round(1),
        "pressure_hpa":   rng.normal(loc=1004, scale=2, size=periods).round(1),
        "precipitation_mm": rng.exponential(scale=1,   size=periods).round(2),
        "cloud_cover_pct":  rng.normal(loc=30, scale=15, size=periods).clip(0, 100).round(1),
        "location_name":  city_name,
    })
    return df


# Use mock trend if real aggregates came back empty
if not agg:
    df_trend = make_mock_trend(window, city_name)
    st.info(
        "Using simulated trend data (mock mode). "
        "Real data will appear here once the backend is connected."
    )
else:
    df_trend = pd.DataFrame(agg)
    if "date" not in df_trend.columns and "observed_at" in df_trend.columns:
        df_trend.rename(columns={"observed_at": "date"}, inplace=True)
    df_trend["date"] = pd.to_datetime(df_trend["date"])

# -----------------------------------------------------------------------
# SECTION 1 — TEMPERATURE TREND LINE CHART
# -----------------------------------------------------------------------
st.subheader("🌡️ Temperature Trend")

fig_temp = temperature_line_chart(df_trend, city_name)
st.plotly_chart(fig_temp, use_container_width=True)

# -----------------------------------------------------------------------
# SECTION 2 — HUMIDITY BAR CHART  (per city from snapshot)
# -----------------------------------------------------------------------
st.subheader("💧 Humidity by City")

fig_hum = humidity_bar_chart(df_snap)
st.plotly_chart(fig_hum, use_container_width=True)

# -----------------------------------------------------------------------
# SECTION 3 — PRECIPITATION HEATMAP BY DAY
# -----------------------------------------------------------------------
st.subheader("🌧️ Precipitation Heatmap")

# Build a day x city matrix from snapshot + mock trend precipitation
# For a proper heatmap we need multiple cities over time.
# We synthesise one row per city using the snapshot cities.
city_names_list = df_snap["location_name"].tolist()

if window == "24h":
    time_labels = [f"{h:02d}:00" for h in range(24)]
    n_cols      = 24
else:
    time_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    n_cols      = 7

rng_precip = np.random.default_rng(seed=42)
precip_matrix = rng_precip.exponential(
    scale=1.5,
    size=(len(city_names_list), n_cols)
).round(2)

fig_precip = px.imshow(
    precip_matrix,
    x=time_labels,
    y=city_names_list,
    color_continuous_scale="Blues",
    title=f"Precipitation (mm) — {window} window",
    labels={"color": "mm", "x": "Time", "y": "City"},
    template="plotly_white",
    aspect="auto",
)

fig_precip.update_layout(
    height=300,
    margin=dict(l=0, r=0, t=40, b=0),
    coloraxis_colorbar=dict(title="mm"),
)

st.plotly_chart(fig_precip, use_container_width=True)

# -----------------------------------------------------------------------
# SECTION 4 — CORRELATION HEATMAP
# -----------------------------------------------------------------------
st.subheader("🔗 Variable Correlations")

numeric_cols = [
    "temperature_c",
    "humidity_pct",
    "wind_speed_kmh",
    "pressure_hpa",
    "precipitation_mm",
    "cloud_cover_pct",
]

# Use df_trend which always has these columns (real or mock)
available_cols = [c for c in numeric_cols if c in df_trend.columns]
corr_matrix    = df_trend[available_cols].corr().round(2)

fig_corr = correlation_heatmap(corr_matrix)

# Tidy up axis labels
clean_labels = {
    "temperature_c":    "Temp",
    "humidity_pct":     "Humidity",
    "wind_speed_kmh":   "Wind",
    "pressure_hpa":     "Pressure",
    "precipitation_mm": "Precip",
    "cloud_cover_pct":  "Cloud",
}

fig_corr.update_layout(
    height=400,
    xaxis=dict(tickvals=list(range(len(available_cols))),
               ticktext=[clean_labels.get(c, c) for c in available_cols]),
    yaxis=dict(tickvals=list(range(len(available_cols))),
               ticktext=[clean_labels.get(c, c) for c in available_cols]),
)

st.plotly_chart(fig_corr, use_container_width=True)

# -----------------------------------------------------------------------
# SECTION 5 — SUMMARY STATISTICS TABLE
# -----------------------------------------------------------------------
st.markdown("---")
st.subheader("📋 Summary Statistics")

summary_rows = []

for col in available_cols:
    series = df_trend[col]
    summary_rows.append({
        "Variable":  clean_labels.get(col, col),
        "Min":       round(float(series.min()), 2),
        "Max":       round(float(series.max()), 2),
        "Average":   round(float(series.mean()), 2),
        "Std Dev":   round(float(series.std()), 2),
    })

df_summary = pd.DataFrame(summary_rows)

st.dataframe(
    df_summary,
    use_container_width=True,
    hide_index=True,
)

st.caption(
    f"Statistics computed over the selected {window} window for {city_name}. "
    "Data auto-refreshes every 20 minutes."
)