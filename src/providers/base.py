"""Provider interface for weather forecast retrieval."""

from abc import ABC, abstractmethod
from typing import Dict, List


class BaseForecastProvider(ABC):
    """Base interface for all weather data providers."""

    @abstractmethod
    def fetch_10day_forecast(self, location: str) -> Dict:
        """Return a dict with keys: date_range, days, and source."""
        raise NotImplementedError
