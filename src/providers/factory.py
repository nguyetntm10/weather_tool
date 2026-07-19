"""Factory for weather data providers."""

import logging

from config.config import WEATHER_PROVIDER
from src.providers.accuweather_api_provider import AccuWeatherApiProvider
from src.providers.base import BaseForecastProvider

logger = logging.getLogger(__name__)


def build_provider() -> BaseForecastProvider:
    logger.info("Building weather provider: %s", WEATHER_PROVIDER)
    if WEATHER_PROVIDER == "accuweather_api":
        return AccuWeatherApiProvider()
    raise ValueError(
        f"Unsupported weather provider: {WEATHER_PROVIDER!r}. "
        "Only 'accuweather_api' is supported. "
        "Set WEATHER_PROVIDER = 'accuweather_api' in config/config.py."
    )
