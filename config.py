import os
from dotenv import load_dotenv
load_dotenv() # reads .env file automatically
# --- Backend URLs - change these when backend dev shares his URL ---
BASE_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')
WS_URL = os.getenv('WS_URL', 'ws://localhost:8000/ws')
# --- REST Endpoints ---
LOCATIONS_URL = f'{BASE_URL}/api/locations'
SNAPSHOT_URL = f'{BASE_URL}/api/snapshot'
AGGREGATES_URL = f'{BASE_URL}/api/aggregates'
HEALTH_URL = f'{BASE_URL}/health/ready'
# --- Dashboard Settings ---
REFRESH_INTERVAL = 1200 # 20 minutes in seconds
DEFAULT_CITY_ID = 0
# --- Alert Thresholds ---
HEATWAVE_THRESHOLD = 40 # degrees C
FREEZE_THRESHOLD = 0 # degrees C
HEAVY_RAIN_MM = 10 # mm per hour
HIGH_WIND_KMH = 60 # km/h