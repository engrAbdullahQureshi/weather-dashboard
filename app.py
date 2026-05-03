import streamlit as st
from components.api_client import get_locations, get_snapshot, check_health

# -----------------------------------------------------------------------
# PAGE CONFIG  (must be the very first Streamlit call)
# -----------------------------------------------------------------------
st.set_page_config(
    page_title="Weather Analytics Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------
# CUSTOM CSS  — clean, professional look
# -----------------------------------------------------------------------
st.markdown("""
<style>
/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #0f172a;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

/* Sidebar selectbox label */
[data-testid="stSidebar"] label {
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    font-size: 0.85rem !important;
    text-transform: uppercase !important;
    color: #94a3b8 !important;
}

/* Status badge helper classes */
.status-online {
    display: inline-block;
    background-color: #166534;
    color: #bbf7d0;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
}

.status-offline {
    display: inline-block;
    background-color: #7f1d1d;
    color: #fecaca;
    padding: 4px 12px;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
}

/* Hero card on the home page */
.hero-card {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
    border-radius: 16px;
    padding: 40px 48px;
    color: white;
    margin-bottom: 24px;
}

.hero-card h1 {
    font-size: 2.2rem;
    font-weight: 800;
    margin-bottom: 8px;
    color: white !important;
}

.hero-card p {
    font-size: 1.05rem;
    color: #94a3b8;
    margin: 0;
}

/* Info box cards */
.info-card {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #3b82f6;
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 12px;
}

.info-card h4 {
    margin: 0 0 4px 0;
    font-size: 0.95rem;
    font-weight: 700;
    color: #1e293b;
}

.info-card p {
    margin: 0;
    font-size: 0.875rem;
    color: #64748b;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------
# SESSION STATE  — initialise once, persist across page navigations
# -----------------------------------------------------------------------
if "city_id" not in st.session_state:
    st.session_state["city_id"] = 0

if "city_name" not in st.session_state:
    st.session_state["city_name"] = "Karachi"

# -----------------------------------------------------------------------
# SIDEBAR
# -----------------------------------------------------------------------
with st.sidebar:

    # --- App branding ---
    st.markdown("## 🌤️ Weather Dashboard")
    st.markdown("*Group 101 — AI620*")
    st.divider()

    # --- Load city list ---
    locations = get_locations()   # returns list of dicts from api_client

    if locations:
        city_names = [loc["location_name"] for loc in locations]
        city_ids   = [loc["location_id"]   for loc in locations]

        # Find the index of the currently selected city
        try:
            current_index = city_ids.index(st.session_state["city_id"])
        except ValueError:
            current_index = 0

        # City selector dropdown
        selected_name = st.selectbox(
            "Select City",
            options=city_names,
            index=current_index,
        )

        # Update session state when selection changes
        selected_index = city_names.index(selected_name)
        st.session_state["city_id"]   = city_ids[selected_index]
        st.session_state["city_name"] = selected_name

    else:
        st.warning("Could not load city list.")

    st.divider()

    # --- Backend health check ---
    st.markdown("**BACKEND STATUS**")
    is_healthy = check_health()

    if is_healthy:
        st.markdown(
            '<span class="status-online">● Connected</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="status-offline">● Offline / Mock</span>',
            unsafe_allow_html=True,
        )

    st.caption("Data refreshes every 20 minutes.")
    st.divider()

    # --- Navigation hint ---
    st.markdown("**PAGES**")
    st.markdown("- 📊 Overview")
    st.markdown("- 📈 Analytics")
    st.markdown("- 🏆 Rankings")
    st.markdown("- 🚨 Alerts")
    st.markdown("- 🔬 Data Quality")
    st.caption("Use the arrows above to navigate.")

# -----------------------------------------------------------------------
# HOME PAGE CONTENT
# -----------------------------------------------------------------------

# Hero banner
st.markdown("""
<div class="hero-card">
    <h1>🌤️ Weather Analytics Dashboard</h1>
    <p>Real-time weather insights across Pakistani cities — powered by Open-Meteo, Kafka, and FastAPI.</p>
</div>
""", unsafe_allow_html=True)

# Currently selected city callout
st.info(
    f"📍 **Active city:** {st.session_state['city_name']}  "
    f"(ID: {st.session_state['city_id']})  —  "
    f"Change it in the sidebar dropdown above."
)

st.markdown("---")

# Quick-start cards
st.subheader("Quick Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
<div class="info-card">
    <h4>📊 Overview Page</h4>
    <p>Live temperature, humidity, wind, and pressure cards for the selected city, plus a map of all locations.</p>
</div>
""", unsafe_allow_html=True)

with col2:
    st.markdown("""
<div class="info-card">
    <h4>📈 Analytics Page</h4>
    <p>24-hour and 7-day trend charts with min / max / average summary tables per variable.</p>
</div>
""", unsafe_allow_html=True)

with col3:
    st.markdown("""
<div class="info-card">
    <h4>🏆 Rankings Page</h4>
    <p>Top 5 hottest, coldest, and windiest cities ranked in real time across all monitored locations.</p>
</div>
""", unsafe_allow_html=True)

col4, col5, col6 = st.columns(3)

with col4:
    st.markdown("""
<div class="info-card">
    <h4>🚨 Alerts Page</h4>
    <p>Active heatwave, freeze, heavy-rain, and high-wind alerts with colour-coded severity badges.</p>
</div>
""", unsafe_allow_html=True)

with col5:
    st.markdown("""
<div class="info-card">
    <h4>🔬 Data Quality Page</h4>
    <p>Anomaly detections, pipeline health, and backend system diagnostics for the whole team.</p>
</div>
""", unsafe_allow_html=True)

with col6:
    st.markdown("""
<div class="info-card">
    <h4>⚙️ Data Source</h4>
    <p>Open-Meteo historical + forecast API. Pipeline ingests every 20 minutes via Prefect + Supabase.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Latest snapshot preview on the home page
st.subheader(f"Latest Snapshot — {st.session_state['city_name']}")

snapshot_all = get_snapshot()

# Find just the selected city's row
city_data = None
for row in snapshot_all:
    if row["location_id"] == st.session_state["city_id"]:
        city_data = row
        break

if city_data:
    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        label="🌡️ Temperature",
        value=f"{city_data['temperature_c']} °C",
    )
    m2.metric(
        label="💧 Humidity",
        value=f"{city_data['humidity_pct']} %",
    )
    m3.metric(
        label="💨 Wind Speed",
        value=f"{city_data['wind_speed_kmh']} km/h",
    )
    m4.metric(
        label="🔵 Pressure",
        value=f"{city_data['pressure_hpa']} hPa",
    )

    st.caption(f"Observed at: {city_data['observed_at']}")

else:
    st.warning(
        f"No snapshot data found for {st.session_state['city_name']}. "
        "This city may not be in the mock data yet."
    )

st.markdown("---")
st.caption("Weather Analytics Dashboard  |  Group 101  |  AI620 — Fundamentals of Data Engineering  |  LUMS")