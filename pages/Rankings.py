import streamlit as st
import pandas as pd
import plotly.express as px
from components.api_client import get_snapshot

# -----------------------------------------------------------------------
# PAGE TITLE
# -----------------------------------------------------------------------
st.title("City Rankings")
st.caption("Top 5 cities ranked by temperature, wind, and precipitation.")

# -----------------------------------------------------------------------
# CACHED DATA LOADER
# -----------------------------------------------------------------------
@st.cache_data(ttl=1200)
def load_snapshot():
    return get_snapshot()

df = pd.DataFrame(load_snapshot())

st.markdown("---")

# -----------------------------------------------------------------------
# DERIVE TOP 5 LISTS
# -----------------------------------------------------------------------
top_hot  = df.nlargest(5,  "temperature_c")
top_cold = df.nsmallest(5, "temperature_c")
top_wind = df.nlargest(5,  "wind_speed_kmh")
top_wet  = df.nlargest(5,  "precipitation_mm")

# -----------------------------------------------------------------------
# ROW 1 — HOTTEST and COLDEST side by side
# -----------------------------------------------------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("🔥 Top 5 Hottest Cities")

    fig_hot = px.bar(
        top_hot,
        x="location_name",
        y="temperature_c",
        text="temperature_c",
        color="temperature_c",
        color_continuous_scale="Reds",
        range_color=[df["temperature_c"].min(), df["temperature_c"].max()],
        labels={"location_name": "City", "temperature_c": "Temp (°C)"},
        template="plotly_white",
    )

    fig_hot.update_traces(
        texttemplate="%{text} °C",
        textposition="outside",
    )

    fig_hot.update_layout(
        showlegend=False,
        coloraxis_showscale=False,
        xaxis_title="City",
        yaxis_title="Temperature (°C)",
        height=380,
        margin=dict(t=20, b=20),
    )

    st.plotly_chart(fig_hot, use_container_width=True)

with col2:
    st.subheader("🧊 Top 5 Coldest Cities")

    fig_cold = px.bar(
        top_cold,
        x="location_name",
        y="temperature_c",
        text="temperature_c",
        color="temperature_c",
        color_continuous_scale="Blues_r",
        range_color=[df["temperature_c"].min(), df["temperature_c"].max()],
        labels={"location_name": "City", "temperature_c": "Temp (°C)"},
        template="plotly_white",
    )

    fig_cold.update_traces(
        texttemplate="%{text} °C",
        textposition="outside",
    )

    fig_cold.update_layout(
        showlegend=False,
        coloraxis_showscale=False,
        xaxis_title="City",
        yaxis_title="Temperature (°C)",
        height=380,
        margin=dict(t=20, b=20),
    )

    st.plotly_chart(fig_cold, use_container_width=True)

st.markdown("---")

# -----------------------------------------------------------------------
# ROW 2 — WINDIEST and WETTEST side by side
# -----------------------------------------------------------------------
col3, col4 = st.columns(2)

with col3:
    st.subheader("💨 Top 5 Windiest Cities")

    fig_wind = px.bar(
        top_wind,
        x="location_name",
        y="wind_speed_kmh",
        text="wind_speed_kmh",
        color="wind_speed_kmh",
        color_continuous_scale="Teal",
        range_color=[0, df["wind_speed_kmh"].max()],
        labels={"location_name": "City", "wind_speed_kmh": "Wind (km/h)"},
        template="plotly_white",
    )

    fig_wind.update_traces(
        texttemplate="%{text} km/h",
        textposition="outside",
    )

    fig_wind.update_layout(
        showlegend=False,
        coloraxis_showscale=False,
        xaxis_title="City",
        yaxis_title="Wind Speed (km/h)",
        height=380,
        margin=dict(t=20, b=20),
    )

    st.plotly_chart(fig_wind, use_container_width=True)

with col4:
    st.subheader("🌧️ Top 5 Wettest Cities")

    # Handle case where all precipitation is 0 in mock data
    if top_wet["precipitation_mm"].sum() == 0:
        st.info(
            "No precipitation recorded in current snapshot. "
            "This chart will populate when rain data is available."
        )
    else:
        fig_wet = px.bar(
            top_wet,
            x="location_name",
            y="precipitation_mm",
            text="precipitation_mm",
            color="precipitation_mm",
            color_continuous_scale="Blues",
            range_color=[0, df["precipitation_mm"].max()],
            labels={"location_name": "City", "precipitation_mm": "Precip (mm)"},
            template="plotly_white",
        )

        fig_wet.update_traces(
            texttemplate="%{text} mm",
            textposition="outside",
        )

        fig_wet.update_layout(
            showlegend=False,
            coloraxis_showscale=False,
            xaxis_title="City",
            yaxis_title="Precipitation (mm)",
            height=380,
            margin=dict(t=20, b=20),
        )

        st.plotly_chart(fig_wet, use_container_width=True)

st.markdown("---")

# -----------------------------------------------------------------------
# FULL RANKINGS TABLE — all cities sorted by temperature
# -----------------------------------------------------------------------
st.subheader("📋 Full Rankings Table")

# Build a clean display table with rank numbers
df_ranked = df[[
    "location_name",
    "temperature_c",
    "humidity_pct",
    "wind_speed_kmh",
    "pressure_hpa",
    "precipitation_mm",
]].copy()

df_ranked = df_ranked.sort_values("temperature_c", ascending=False).reset_index(drop=True)
df_ranked.index = df_ranked.index + 1   # start rank at 1 not 0
df_ranked.index.name = "Rank"

df_ranked.columns = [
    "City",
    "Temp (°C)",
    "Humidity (%)",
    "Wind (km/h)",
    "Pressure (hPa)",
    "Precip (mm)",
]

st.dataframe(df_ranked, use_container_width=True)

st.caption("Rankings are based on the latest snapshot. Data auto-refreshes every 20 minutes.")