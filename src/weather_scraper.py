"""Weather scraper facade using API-first provider architecture."""

import logging
import time
from pathlib import Path
from typing import Dict, List, Optional

import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.config import LOCATION, MAX_RETRIES, RETRY_WAIT
from src.providers.factory import build_provider

logger = logging.getLogger(__name__)


class WeatherScraper:
    """Facade class kept for backward compatibility with scheduler/tests."""

    def __init__(self, location: str = LOCATION):
        self.location = location
        self.provider = build_provider()
        self.weather_data: List[Dict] = []
        self.date_range: Optional[str] = None
        self.source_url: Optional[str] = None

    def scrape_daily_forecasts(self) -> List[Dict]:
        payload = self.provider.fetch_10day_forecast(self.location)
        self.date_range = payload.get("date_range")
        self.source_url = payload.get("source")
        self.weather_data = payload.get("days", [])
        return self.weather_data

    def get_forecast_days(self) -> int:
        return len(self.weather_data)

    def scrape_with_retry(self) -> List[Dict]:
        for attempt in range(MAX_RETRIES):
            try:
                logger.info("Scraping attempt %s/%s", attempt + 1, MAX_RETRIES)
                data = self.scrape_daily_forecasts()
                if data:
                    logger.info("Retrieved %s forecast days", len(data))
                    return data
                logger.warning("Provider returned empty data on attempt %s", attempt + 1)
            except Exception as exc:  # noqa: BLE001
                logger.error("Error in scrape attempt %s: %s", attempt + 1, exc)

            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_WAIT)

        logger.error("Failed to retrieve forecast after %s attempts", MAX_RETRIES)
        return []

    def close(self) -> None:
        """No-op kept for backward compatibility."""
        return None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = WeatherScraper(LOCATION)
    data = scraper.scrape_with_retry()
    print(f"Scraped {len(data)} days of weather data")
