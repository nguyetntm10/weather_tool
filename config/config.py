"""
Configuration file for Weather Tools
"""

from pathlib import Path

# Project Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "data" / "reports"
LOGS_DIR = PROJECT_ROOT / "logs"

# Create directories if not exist
for directory in [DATA_RAW_DIR, DATA_PROCESSED_DIR, REPORTS_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

LOCATION = "Hanoi"  # Change this to your local city

# Provider Configuration (API-first)
WEATHER_PROVIDER = "accuweather_api"  # Stable default public API provider
REQUEST_TIMEOUT_SECONDS = 30
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0.0.0 Safari/537.36"
)

# Scheduler Configuration
SCHEDULE_INTERVAL = 60  # Run every 60 minutes (1 hour)
MAX_RETRIES = 3  # Max retry attempts if scraping fails
RETRY_WAIT = 5  # Wait seconds before retry

# Data Configuration
SAVE_RAW_JSON = True
SAVE_PROCESSED_CSV = True
GENERATE_REPORT = True

# Logging Configuration
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = LOGS_DIR / "weather_app.log"

# Temperature Conversion Tolerance (for F/C validation)
TEMP_TOLERANCE = 0.5  # degrees

# Days to retrieve (usually 10 days)
FORECAST_DAYS = 10
MIN_EXPECTED_DAYS_FOR_SMOKE = 3

print(f"Configuration loaded. Project root: {PROJECT_ROOT}")
