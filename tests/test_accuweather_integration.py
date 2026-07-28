"""Optional live integration test for the AccuWeather API provider.

Skipped by default. To run:
    setx ACCUWEATHER_API_KEY <your-key>          (once, then open a new shell)
    $env:RUN_LIVE_ACCUWEATHER_TESTS = "true"
    python -m unittest tests.test_accuweather_integration
"""

import os
import sys
import unittest
from pathlib import Path

# Ensure imports work whether unittest is run from project root or tests/.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.providers.accuweather_api_provider import AccuWeatherApiProvider


RUN_LIVE = os.getenv("RUN_LIVE_ACCUWEATHER_TESTS", "false").lower() in {"1", "true", "yes"}
HAS_KEY = bool(os.getenv("ACCUWEATHER_API_KEY"))


@unittest.skipUnless(
    RUN_LIVE and HAS_KEY,
    "Set RUN_LIVE_ACCUWEATHER_TESTS=true and ACCUWEATHER_API_KEY to run",
)
class TestAccuWeatherApiLive(unittest.TestCase):
    def test_live_ten_day_forecast(self):
        provider = AccuWeatherApiProvider()
        payload = provider.fetch_10day_forecast("Hanoi")

        self.assertIn("days", payload)
        days = payload["days"]
        self.assertGreaterEqual(len(days), 1, "expected at least 1 forecast day")

        for day in days:
            self.assertIn("date", day)
            self.assertIn("day", day)
            self.assertIn("night", day)

            sub_periods = (
                ("day", "morning"),
                ("day", "afternoon"),
                ("night", "evening"),
                ("night", "overnight"),
            )
            for block_name, period_name in sub_periods:
                period = day[block_name][period_name]
                self.assertIn("temperature_f", period)
                self.assertIn("temperature_c", period)

                temp_f = period["temperature_f"]
                temp_c = period["temperature_c"]
                if temp_f is not None and temp_c is not None:
                    # Cross-check: converting F to C should match reported C within 0.2°
                    expected_c = round((temp_f - 32) * 5 / 9, 1)
                    self.assertAlmostEqual(
                        temp_c, expected_c, delta=0.2,
                        msg=f"C/F mismatch in {day['date']} {block_name}/{period_name}: "
                            f"{temp_f}F vs {temp_c}C (expected ~{expected_c}C)",
                    )


if __name__ == "__main__":
    unittest.main()
