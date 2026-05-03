import streamlit as st
import pandas as pd
import plotly.express as px
from components.api_client import get_snapshot, get_locations

# -----------------------------------------------------------------------
# PAGE TITLE
# -----------------------------------------------------------------------
st.title("Current Weather Conditions")
st.caption("Live snapshot for all monitored cities. Refreshes every 20 minutes.")

# -----------------------------------------------------------------------
# CACHED DATA LOADER  — ttl=1200 means Streamlit re-fetches after 20 min
# -----------------------------------------------------------------------
@st.cache_data(ttl=1200)
def load_snapshot():
    return get_snapshot()

@st.cache_data(ttl=1200)
def load_locations():
    return get_locations()

# -----------------------------------------------------------------------
# LOAD DATA
# -----------------------------------------------------------------------
snapshot_data  = load_snapshot()
locations_data = load_locations()

df         = pd.DataFrame(snapshot_data)
df_locs    = pd.DataFrame(locations_data)

# -----------------------------------------------------------------------
# CITY SELECTOR
# (reads default city from session_state set in app.py sidebar)
# -----------------------------------------------------------------------
city_names = df["location_name"].tolist()

# Use the city already selected in the sidebar if possible
default_city = st.session_state.get("city_name", city_names[0])
if default_city not in city_names:
    default_city = city_names[0]

city = st.selectbox(
    "Select City",
    options=city_names,
    index=city_names.index(default_city),
)

# Keep session_state in sync if user changes it here
st.session_state["city_name"] = city
st.session_state["city_id"]   = int(
    df[df["location_name"] == city]["location_id"].iloc[0]
)

# Get the single row for the selected city
row = df[df["location_name"] == city].iloc[0]

st.markdown("---")

# -----------------------------------------------------------------------
# ROW 1 — 4 MAIN METRIC CARDS
# -----------------------------------------------------------------------
st.subheader(f"📍 {city} — Current Conditions")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    label="🌡️ Temperature",
    value=f"{row['temperature_c']} °C",
)

col2.metric(
    label="💧 Humidity",
    value=f"{row['humidity_pct']} %",
)

col3.metric(
    label="💨 Wind Speed",
    value=f"{row['wind_speed_kmh']} km/h",
)

col4.metric(
    label="🔵 Pressure",
    value=f"{row['pressure_hpa']} hPa",
)

# -----------------------------------------------------------------------
# ROW 2 — FEELS-LIKE + CLOUD COVER + PRECIPITATION + TIMESTAMP
# -----------------------------------------------------------------------
col5, col6, col7, col8 = st.columns(4)

# Feels-like formula (simplified Steadman approximation):
# feels_like = T - 0.4 * (T - 10) * (1 - H/100)
# Works reasonably for temperatures above 10 C
T = row["temperature_c"]
H = row["humidity_pct"]
feels_like = round(T - 0.4 * (T - 10) * (1 - H / 100), 1)

col5.metric(
    label="🤔 Feels Like",
    value=f"{feels_like} °C",
)

col6.metric(
    label="☁️ Cloud Cover",
    value=f"{row['cloud_cover_pct']} %",
)

col7.metric(
    label="🌧️ Precipitation",
    value=f"{row['precipitation_mm']} mm",
)

col8.metric(
    label="🕐 Last Updated",
    value=str(row["observed_at"])[:16].replace("T", "  "),
)

st.markdown("---")

# -----------------------------------------------------------------------
# MAP — all cities plotted on a scatter_geo map
# -----------------------------------------------------------------------
st.subheader("🗺️ All Monitored Cities")

# Merge snapshot temperatures onto location coordinates for the map
df_map = df_locs.merge(
    df[["location_id", "temperature_c"]],
    on="location_id",
    how="left",
)

fig_map = px.scatter_geo(
    df_map,
    lat="latitude",
    lon="longitude",
    text="location_name",
    color="temperature_c",
    size=[14] * len(df_map),          # uniform dot size
    color_continuous_scale="RdYlBu_r",
    range_color=[0, 45],
    title="City Temperatures (°C)",
    template="plotly_white",
    projection="natural earth",
    hover_name="location_name",
    hover_data={"temperature_c": True, "latitude": False, "longitude": False},
    labels={"temperature_c": "Temp (°C)"},
)

fig_map.update_traces(
    textposition="top center",
    marker=dict(line=dict(width=1, color="white")),
)

fig_map.update_geos(
    showcountries=True,
    countrycolor="lightgrey",
    showcoastlines=True,
    coastlinecolor="lightgrey",
    showland=True,
    landcolor="#f8fafc",
    showocean=True,
    oceancolor="#e0f2fe",
    fitbounds="locations",   # auto-zoom to fit all city dots
)

fig_map.update_layout(
    height=480,
    margin=dict(l=0, r=0, t=40, b=0),
    coloraxis_colorbar=dict(title="°C"),
)

st.plotly_chart(fig_map, use_container_width=True)

# -----------------------------------------------------------------------
# SNAPSHOT TABLE — all cities at a glance
# -----------------------------------------------------------------------
st.markdown("---")
st.subheader("📋 All Cities Snapshot")

# Build a display-friendly table
df_display = df[[
    "location_name",
    "temperature_c",
    "humidity_pct",
    "wind_speed_kmh",
    "pressure_hpa",
    "cloud_cover_pct",
    "precipitation_mm",
]].copy()

df_display.columns = [
    "City",
    "Temp (°C)",
    "Humidity (%)",
    "Wind (km/h)",
    "Pressure (hPa)",
    "Cloud Cover (%)",
    "Precip (mm)",
]

df_display = df_display.sort_values("Temp (°C)", ascending=False).reset_index(drop=True)

st.dataframe(
    df_display,
    use_container_width=True,
    hide_index=True,
)

st.caption("Data auto-refreshes every 20 minutes via st.cache_data(ttl=1200).")