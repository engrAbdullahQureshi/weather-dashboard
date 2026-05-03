import requests
from config import SNAPSHOT_URL, LOCATIONS_URL, AGGREGATES_URL, HEALTH_URL

USE_MOCK = False

# --- Mock data (kept as fallback, not used when USE_MOCK = False) ---
MOCK_LOCATIONS = [
    {'location_id': 0, 'location_name': 'Karachi',
     'latitude': 24.85, 'longitude': 66.99},
    {'location_id': 1, 'location_name': 'Lahore',
     'latitude': 31.55, 'longitude': 74.35},
    {'location_id': 2, 'location_name': 'Islamabad',
     'latitude': 33.72, 'longitude': 73.04},
    {'location_id': 3, 'location_name': 'Multan',
     'latitude': 30.19, 'longitude': 71.47},
]

MOCK_SNAPSHOT = [
    {'location_id': 0, 'location_name': 'Karachi',
     'temperature_c': 34.2, 'humidity_pct': 61,
     'precipitation_mm': 0.0, 'wind_speed_kmh': 14.3,
     'pressure_hpa': 1003.7, 'cloud_cover_pct': 20,
     'observed_at': '2026-05-03T10:00:00Z'},
    {'location_id': 1, 'location_name': 'Lahore',
     'temperature_c': 38.5, 'humidity_pct': 42,
     'precipitation_mm': 0.0, 'wind_speed_kmh': 10.1,
     'pressure_hpa': 1008.2, 'cloud_cover_pct': 5,
     'observed_at': '2026-05-03T10:00:00Z'},
]

# --- API Functions ---
def get_locations():
    if USE_MOCK:
        return MOCK_LOCATIONS
    raw = requests.get(LOCATIONS_URL, timeout=10).json()
    # Backend returns "name" — normalise to "location_name" so all pages work
    for loc in raw:
        if 'name' in loc and 'location_name' not in loc:
            loc['location_name'] = loc['name']
    return raw

def get_snapshot():
    if USE_MOCK:
        return MOCK_SNAPSHOT
    return requests.get(SNAPSHOT_URL, timeout=10).json()

def get_aggregates(location_id, window='24h'):
    if USE_MOCK:
        return []
    raw = requests.get(
        AGGREGATES_URL,
        params={'location_id': location_id, 'window': window},
        timeout=10
    ).json()
    # Backend field names differ from what our Analytics page expects.
    # We translate here so no page code needs changing.
    normalised = []
    for row in raw:
        normalised.append({
            'date':             row.get('bucket'),
            'temperature_c':    row.get('temp_mean'),
            'temp_min':         row.get('temp_min'),
            'temp_max':         row.get('temp_max'),
            'precipitation_mm': row.get('precip_sum'),
            'wind_speed_kmh':   row.get('wind_mean'),
            'pressure_hpa':     row.get('pressure_mean'),
            'location_name':    row.get('location_name', ''),
        })
    return normalised

def check_health():
    if USE_MOCK:
        return True
    try:
        r = requests.get(HEALTH_URL, timeout=5)
        return r.json().get('status') == 'ok'
    except:
        return False