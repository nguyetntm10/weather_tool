"""AccuWeather official REST API provider.

Uses https://developer.accuweather.com endpoints:
    1. Locations API   - resolve city name to a location key
    2. 10-Day Daily    - retrieve 10-day daily forecast (Day + Night periods)

Requires an API key. Set the environment variable ACCUWEATHER_API_KEY before
running. Sign up at https://developer.accuweather.com to get a free key
(Core Weather Limited Trial: 50 calls / day, enough for hourly runs).
"""

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import requests

from config.config import FORECAST_DAYS, REQUEST_TIMEOUT_SECONDS, USER_AGENT
from src.providers.base import BaseForecastProvider

logger = logging.getLogger(__name__)

ACCUWEATHER_BASE_URL = "http://dataservice.accuweather.com"
LOCATION_SEARCH_ENDPOINT = "/locations/v1/cities/search"
TEN_DAY_FORECAST_ENDPOINT = "/forecasts/v1/daily/10day/{location_key}"
FIVE_DAY_FORECAST_ENDPOINT = "/forecasts/v1/daily/5day/{location_key}"


class AccuWeatherApiProvider(BaseForecastProvider):
    """Fetch 10-day forecast from AccuWeather official REST API."""

    def __init__(self, api_key: Optional[str] = None, timeout: int = REQUEST_TIMEOUT_SECONDS):
        self.api_key = api_key or os.getenv("ACCUWEATHER_API_KEY") or self._read_key_from_dotenv() or self._read_key_from_config()
        if not self.api_key:
            raise RuntimeError(
                "AccuWeather API key not found. Either:\n"
                "  1) Set env var:  $env:ACCUWEATHER_API_KEY = \"your_key\"\n"
                "  2) Or add to .env file:  ACCUWEATHER_API_KEY=your_key\n"
                "  3) Or add to config/config.py:  ACCUWEATHER_API_KEY = \"your_key\"\n"
                "Get a free key at https://developer.accuweather.com."
            )
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})

    @staticmethod
    def _read_key_from_dotenv() -> Optional[str]:
        """Read ACCUWEATHER_API_KEY from .env file in project root."""
        try:
            env_path = Path(__file__).resolve().parent.parent.parent / ".env"
            if not env_path.is_file():
                return None
            with open(env_path, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line.startswith("#") or "=" not in line:
                        continue
                    key, _, value = line.partition("=")
                    if key.strip() == "ACCUWEATHER_API_KEY":
                        return value.strip().strip("'\"") or None
        except Exception:  # noqa: BLE001
            pass
        return None

    @staticmethod
    def _read_key_from_config() -> Optional[str]:
        """Fallback: read ACCUWEATHER_API_KEY attribute from config/config.py if present."""
        try:
            from config import config as _cfg  # local import to avoid circular import at module load
            return getattr(_cfg, "ACCUWEATHER_API_KEY", None)
        except Exception:  # noqa: BLE001
            return None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def fetch_10day_forecast(self, location: str) -> Dict:
        location_key, display_name = self._resolve_location_key(location)
        payload = self._fetch_daily_forecast(location_key)

        days = self._build_days(payload)
        if not days:
            raise RuntimeError("AccuWeather returned no forecast data")

        return {
            "date_range": self._build_date_range(days),
            "days": days[:FORECAST_DAYS],
            "source": (
                f"https://www.accuweather.com/en/vn/{display_name.split(',')[0].lower()}/"
                f"{location_key}/daily-weather-forecast/{location_key}"
            ),
            "location_name": display_name,
            "headline": payload.get("Headline", {}).get("Text"),
        }

    # ------------------------------------------------------------------
    # Location resolution
    # ------------------------------------------------------------------
    def _resolve_location_key(self, location: str) -> tuple[str, str]:
        url = f"{ACCUWEATHER_BASE_URL}{LOCATION_SEARCH_ENDPOINT}"
        params = {"apikey": self.api_key, "q": location, "language": "en-us"}
        logger.info("GET %s?q=%s", url, location)
        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        results = response.json() or []

        if not results:
            raise RuntimeError(f"AccuWeather could not resolve location: {location}")

        item = results[0]
        location_key = str(item.get("Key"))
        parts = [
            item.get("LocalizedName"),
            (item.get("AdministrativeArea") or {}).get("LocalizedName"),
            (item.get("Country") or {}).get("LocalizedName"),
        ]
        display_name = ", ".join(part for part in parts if part)
        return location_key, display_name

    # ------------------------------------------------------------------
    # Daily forecast fetch (10-day, fall back to 5-day for free tier)
    # ------------------------------------------------------------------
    def _fetch_daily_forecast(self, location_key: str) -> Dict:
        params = {
            "apikey": self.api_key,
            "details": "true",  # required to include RelativeHumidity + RealFeel
            "metric": "false",  # F first, we convert to C ourselves for validation
            "language": "en-us",
        }

        url_10 = f"{ACCUWEATHER_BASE_URL}{TEN_DAY_FORECAST_ENDPOINT.format(location_key=location_key)}"
        logger.info("GET %s", url_10)
        response = self.session.get(url_10, params=params, timeout=self.timeout)

        if response.status_code == 401:
            raise RuntimeError("AccuWeather rejected the API key (401 Unauthorized).")
        if response.status_code in (403, 429):
            logger.warning(
                "10-day endpoint returned %s (likely quota/plan limit). "
                "Falling back to 5-day free-tier endpoint.",
                response.status_code,
            )
            url_5 = f"{ACCUWEATHER_BASE_URL}{FIVE_DAY_FORECAST_ENDPOINT.format(location_key=location_key)}"
            response = self.session.get(url_5, params=params, timeout=self.timeout)

        response.raise_for_status()
        return response.json()

    # ------------------------------------------------------------------
    # Response → internal schema
    # ------------------------------------------------------------------
    def _build_days(self, payload: Dict) -> List[Dict]:
        forecasts = payload.get("DailyForecasts") or []
        days: List[Dict] = []

        for index, entry in enumerate(forecasts[:FORECAST_DAYS]):
            date_iso = entry.get("Date", "")
            try:
                day_date = datetime.fromisoformat(date_iso).date()
                day_label = day_date.strftime("%A, %B %d")
            except ValueError:
                day_label = date_iso

            temp_min_f = self._pick(entry, "Temperature", "Minimum", "Value")
            temp_max_f = self._pick(entry, "Temperature", "Maximum", "Value")
            realfeel_min_f = self._pick(entry, "RealFeelTemperature", "Minimum", "Value")
            realfeel_max_f = self._pick(entry, "RealFeelTemperature", "Maximum", "Value")

            day_block = entry.get("Day") or {}
            night_block = entry.get("Night") or {}

            day_condition = day_block.get("IconPhrase") or "Unknown"
            night_condition = night_block.get("IconPhrase") or day_condition

            # LongPhrase is the descriptive sentence shown on AccuWeather (e.g. "Rain most of
            # the time"). Fall back to ShortPhrase then IconPhrase if not present.
            day_long_phrase = (
                day_block.get("LongPhrase")
                or day_block.get("ShortPhrase")
                or day_condition
            )
            night_long_phrase = (
                night_block.get("LongPhrase")
                or night_block.get("ShortPhrase")
                or night_condition
            )

            day_humidity = self._pick(day_block, "RelativeHumidity", "Average")
            night_humidity = self._pick(night_block, "RelativeHumidity", "Average")

            # AccuWeather API provides Day and Night as 12-hour blocks.
            # Each block is represented as a parent summary plus two sub-periods:
            #   Day   → Morning (low temp) + Afternoon (high temp)
            #   Night → Evening (high temp) + Overnight (low temp)
            # The parent Day/Night summary carries: Hi/Lo temperature, condition, RealFeel.
            # Humidity is only present at the sub-period level (not on the AccuWeather
            # Day/Night header card), so it is omitted from the parent summary.
            morning = self._make_period(temp_min_f, day_condition, day_long_phrase, realfeel_max_f, day_humidity)
            afternoon = self._make_period(temp_max_f, day_condition, day_long_phrase, realfeel_max_f, day_humidity)
            evening = self._make_period(temp_max_f, night_condition, night_long_phrase, realfeel_min_f, night_humidity)
            overnight = self._make_period(temp_min_f, night_condition, night_long_phrase, realfeel_min_f, night_humidity)

            days.append(
                {
                    "day_index": index + 1,
                    "date": day_label,
                    "day": {
                        "hi_temperature_f": self._round(temp_max_f),
                        "hi_temperature_c": self._f_to_c(temp_max_f),
                        "condition": day_condition,
                        "long_phrase": day_long_phrase,
                        "realfeel_f": self._round(realfeel_max_f),
                        "morning": morning,
                        "afternoon": afternoon,
                    },
                    "night": {
                        "lo_temperature_f": self._round(temp_min_f),
                        "lo_temperature_c": self._f_to_c(temp_min_f),
                        "condition": night_condition,
                        "long_phrase": night_long_phrase,
                        "realfeel_f": self._round(realfeel_min_f),
                        "evening": evening,
                        "overnight": overnight,
                    },
                }
            )

        return days

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _pick(source: Dict, *keys):
        cursor = source
        for key in keys:
            if not isinstance(cursor, dict):
                return None
            cursor = cursor.get(key)
        return cursor

    def _make_period(
        self,
        temperature_f: Optional[float],
        condition: str,
        long_phrase: str,
        realfeel_f: Optional[float],
        humidity: Optional[float],
    ) -> Dict:
        return {
            "temperature_f": self._round(temperature_f),
            "temperature_c": self._f_to_c(temperature_f),
            "condition": condition,
            "long_phrase": long_phrase,
            "realfeel_f": self._round(realfeel_f),
            "humidity": self._round(humidity),
        }

    def _build_date_range(self, days: List[Dict]) -> str:
        if not days:
            return "Unknown Date Range"
        return f"{days[0]['date']} - {days[-1]['date']}"

    @staticmethod
    def _round(value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        return round(float(value), 1)

    @staticmethod
    def _f_to_c(fahrenheit: Optional[float]) -> Optional[float]:
        if fahrenheit is None:
            return None
        return round((float(fahrenheit) - 32) * 5 / 9, 1)
