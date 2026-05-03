import streamlit as st
from components.api_client import get_snapshot
from config import HEATWAVE_THRESHOLD, FREEZE_THRESHOLD, HEAVY_RAIN_MM, HIGH_WIND_KMH

# -----------------------------------------------------------------------
# PAGE TITLE
# -----------------------------------------------------------------------
st.title("Active Alerts")
st.caption("Real-time threshold breach detection across all monitored cities.")

# -----------------------------------------------------------------------
# CACHED DATA LOADER
# -----------------------------------------------------------------------
@st.cache_data(ttl=1200)
def load_snapshot():
    return get_snapshot()

data = load_snapshot()

# -----------------------------------------------------------------------
# ALERT DETECTION
# Check every city against every threshold.
# Each alert is a dict so we can render it generically below.
# -----------------------------------------------------------------------
alerts = []

for city in data:
    name  = city["location_name"]
    temp  = city["temperature_c"]
    rain  = city["precipitation_mm"]
    wind  = city["wind_speed_kmh"]

    # --- Heatwave ---
    if temp >= HEATWAVE_THRESHOLD:
        excess = round(temp - HEATWAVE_THRESHOLD, 1)
        alerts.append({
            "city":       name,
            "type":       "HEATWAVE",
            "icon":       "🔥",
            "value":      f"{temp} °C",
            "threshold":  f"{HEATWAVE_THRESHOLD} °C",
            "excess":     excess,
            "severity":   "HIGH"   if excess >= 5 else "MEDIUM",
            "variable":   "temperature_c",
        })

    # --- Freeze ---
    if temp <= FREEZE_THRESHOLD:
        excess = round(FREEZE_THRESHOLD - temp, 1)
        alerts.append({
            "city":       name,
            "type":       "FREEZE",
            "icon":       "🧊",
            "value":      f"{temp} °C",
            "threshold":  f"{FREEZE_THRESHOLD} °C",
            "excess":     excess,
            "severity":   "HIGH"   if excess >= 5 else "MEDIUM",
            "variable":   "temperature_c",
        })

    # --- Heavy Rain ---
    if rain >= HEAVY_RAIN_MM:
        excess = round(rain - HEAVY_RAIN_MM, 1)
        alerts.append({
            "city":       name,
            "type":       "HEAVY RAIN",
            "icon":       "🌧️",
            "value":      f"{rain} mm",
            "threshold":  f"{HEAVY_RAIN_MM} mm",
            "excess":     excess,
            "severity":   "HIGH"   if excess >= 10 else "MEDIUM",
            "variable":   "precipitation_mm",
        })

    # --- High Wind ---
    if wind >= HIGH_WIND_KMH:
        excess = round(wind - HIGH_WIND_KMH, 1)
        alerts.append({
            "city":       name,
            "type":       "HIGH WIND",
            "icon":       "💨",
            "value":      f"{wind} km/h",
            "threshold":  f"{HIGH_WIND_KMH} km/h",
            "excess":     excess,
            "severity":   "HIGH"   if excess >= 20 else "MEDIUM",
            "variable":   "wind_speed_kmh",
        })

# -----------------------------------------------------------------------
# SUMMARY BAR — how many alerts total
# -----------------------------------------------------------------------
st.markdown("---")

total     = len(alerts)
n_high    = sum(1 for a in alerts if a["severity"] == "HIGH")
n_medium  = sum(1 for a in alerts if a["severity"] == "MEDIUM")

m1, m2, m3 = st.columns(3)
m1.metric("Total Alerts",   total)
m2.metric("High Severity",  n_high)
m3.metric("Med Severity",   n_medium)

st.markdown("---")

# -----------------------------------------------------------------------
# EMPTY STATE
# -----------------------------------------------------------------------
if not alerts:
    st.success("All clear — no active alerts at this time.")
    st.markdown(
        "All cities are currently within safe thresholds for "
        "temperature, precipitation, and wind speed."
    )
    st.markdown("**Current thresholds being monitored:**")
    st.markdown(f"- 🔥 Heatwave:    temperature above **{HEATWAVE_THRESHOLD} °C**")
    st.markdown(f"- 🧊 Freeze:      temperature below **{FREEZE_THRESHOLD} °C**")
    st.markdown(f"- 🌧️ Heavy Rain:  precipitation above **{HEAVY_RAIN_MM} mm/h**")
    st.markdown(f"- 💨 High Wind:   wind speed above **{HIGH_WIND_KMH} km/h**")

# -----------------------------------------------------------------------
# ALERT CARDS
# -----------------------------------------------------------------------
else:
    # Sort: HIGH first, then MEDIUM
    severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    alerts.sort(key=lambda a: severity_order[a["severity"]])

    # CSS for the coloured alert cards
    st.markdown("""
    <style>
    .alert-card {
        border-radius: 10px;
        padding: 18px 24px;
        margin-bottom: 14px;
        border-left: 6px solid;
    }
    .alert-high {
        background-color: #fef2f2;
        border-color: #dc2626;
    }
    .alert-medium {
        background-color: #fffbeb;
        border-color: #d97706;
    }
    .alert-low {
        background-color: #eff6ff;
        border-color: #2563eb;
    }
    .alert-title {
        font-size: 1.05rem;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .alert-detail {
        font-size: 0.875rem;
        color: #475569;
        margin: 0;
    }
    .badge-high   { color: #dc2626; font-weight: 700; }
    .badge-medium { color: #d97706; font-weight: 700; }
    .badge-low    { color: #2563eb; font-weight: 700; }
    </style>
    """, unsafe_allow_html=True)

    for a in alerts:
        sev   = a["severity"].lower()
        css   = f"alert-card alert-{sev}"
        badge = f"badge-{sev}"

        st.markdown(f"""
        <div class="{css}">
            <div class="alert-title">
                {a['icon']} {a['type']} &nbsp;
                <span class="{badge}">[{a['severity']}]</span>
                &nbsp;— {a['city']}
            </div>
            <p class="alert-detail">
                Current value: <strong>{a['value']}</strong>
                &nbsp;|&nbsp;
                Threshold: <strong>{a['threshold']}</strong>
                &nbsp;|&nbsp;
                Exceeded by: <strong>{a['excess']}</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)

# -----------------------------------------------------------------------
# THRESHOLD REFERENCE TABLE (always shown at the bottom)
# -----------------------------------------------------------------------
st.markdown("---")
st.subheader("⚙️ Alert Thresholds")

import pandas as pd

df_thresholds = pd.DataFrame([
    {"Alert Type": "🔥 Heatwave",   "Variable": "Temperature",   "Condition": "Above", "Threshold": f"{HEATWAVE_THRESHOLD} °C"},
    {"Alert Type": "🧊 Freeze",     "Variable": "Temperature",   "Condition": "Below", "Threshold": f"{FREEZE_THRESHOLD} °C"},
    {"Alert Type": "🌧️ Heavy Rain", "Variable": "Precipitation", "Condition": "Above", "Threshold": f"{HEAVY_RAIN_MM} mm/h"},
    {"Alert Type": "💨 High Wind",  "Variable": "Wind Speed",    "Condition": "Above", "Threshold": f"{HIGH_WIND_KMH} km/h"},
])

st.dataframe(df_thresholds, use_container_width=True, hide_index=True)
st.caption(
    "Thresholds are defined in config.py. "
    "Change the values there to adjust what triggers an alert."
)