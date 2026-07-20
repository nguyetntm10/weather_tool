"""Simple API test runner for interview-friendly demo."""

import json
import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List

from config.config import LOCATION, REPORTS_DIR, MIN_EXPECTED_DAYS_FOR_SMOKE
from src.weather_scraper import WeatherScraper

logger = logging.getLogger(__name__)


@dataclass
class ApiTestResult:
    test_name: str
    passed: bool
    details: str


class ApiTestRunner:
    """Run lightweight API-oriented tests against the forecast provider."""

    def __init__(self, location: str = LOCATION):
        self.location = location

    def run_all(self) -> Dict:
        scraper = WeatherScraper(self.location)
        days = scraper.scrape_with_retry()
        source = scraper.source_url
        date_range = scraper.date_range

        results = [
            self._smoke_test(days),
            self._schema_test(days),
            self._business_rule_test(days),
        ]

        summary = {
            "location": self.location,
            "source": source,
            "date_range": date_range,
            "generated_at": datetime.now().isoformat(),
            "total": len(results),
            "passed": sum(1 for result in results if result.passed),
            "failed": sum(1 for result in results if not result.passed),
            "results": [result.__dict__ for result in results],
        }

        summary["report_file"] = self._save_report(summary)
        return summary

    def _smoke_test(self, days: List[Dict]) -> ApiTestResult:
        if not days:
            return ApiTestResult("smoke_forecast_not_empty", False, "No forecast day returned")

        enough_days = len(days) >= MIN_EXPECTED_DAYS_FOR_SMOKE
        detail = f"Returned {len(days)} day(s)"
        return ApiTestResult("smoke_forecast_not_empty", enough_days, detail)

    def _schema_test(self, days: List[Dict]) -> ApiTestResult:
        if not days:
            return ApiTestResult("contract_schema_required_fields", False, "No data to validate schema")

        required_day_fields = {"day_index", "date", "day", "night"}
        required_period_fields = {"temperature_f", "temperature_c", "condition", "realfeel_f", "humidity"}

        sub_periods = (("day", "morning"), ("day", "afternoon"), ("night", "evening"), ("night", "overnight"))

        for idx, day in enumerate(days, start=1):
            missing_day = required_day_fields - set(day.keys())
            if missing_day:
                return ApiTestResult(
                    "contract_schema_required_fields",
                    False,
                    f"Day {idx} missing fields: {sorted(missing_day)}",
                )

            for block_name, period_name in sub_periods:
                period = day.get(block_name, {}).get(period_name, {})
                missing_period = required_period_fields - set(period.keys())
                if missing_period:
                    return ApiTestResult(
                        "contract_schema_required_fields",
                        False,
                        f"Day {idx} {block_name}/{period_name} missing: {sorted(missing_period)}",
                    )

        return ApiTestResult("contract_schema_required_fields", True, "All required fields are present")

    def _business_rule_test(self, days: List[Dict]) -> ApiTestResult:
        checked = 0
        sub_periods = (("day", "morning"), ("day", "afternoon"), ("night", "evening"), ("night", "overnight"))
        for day in days:
            for block_name, period_name in sub_periods:
                period = day.get(block_name, {}).get(period_name, {})
                temp_f = period.get("temperature_f")
                temp_c = period.get("temperature_c")
                humidity = period.get("humidity")

                if temp_f is not None and temp_c is not None:
                    converted_c = round((temp_f - 32) * 5 / 9, 1)
                    if abs(converted_c - float(temp_c)) > 1.0:
                        return ApiTestResult(
                            "business_temperature_consistency",
                            False,
                            f"Mismatch F/C at {day.get('date')} {block_name}/{period_name}: {temp_f}F vs {temp_c}C",
                        )
                    checked += 1

                if humidity is not None and not (0 <= int(humidity) <= 100):
                    return ApiTestResult(
                        "business_temperature_consistency",
                        False,
                        f"Humidity out of range at {day.get('date')} {block_name}/{period_name}: {humidity}",
                    )

        if checked == 0:
            return ApiTestResult("business_temperature_consistency", False, "No comparable F/C values found")

        return ApiTestResult(
            "business_temperature_consistency",
            True,
            f"Validated {checked} F/C pair(s) and humidity ranges",
        )

    def _save_report(self, summary: Dict) -> str:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = REPORTS_DIR / f"api_test_report_{self.location.replace(' ', '_')}_{timestamp}.json"

        with open(report_file, "w", encoding="utf-8") as file:
            json.dump(summary, file, indent=2, ensure_ascii=False)

        logger.info("API test report saved: %s", report_file)
        return str(report_file)


def main() -> int:
    """Run API tests from command line.

    Usage:
        python -m src.api_test_runner
    """
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    runner = ApiTestRunner(LOCATION)
    summary = runner.run_all()

    print("=" * 70)
    print("API TEST SUMMARY")
    print("=" * 70)
    print(f"Location   : {summary['location']}")
    print(f"Date Range : {summary.get('date_range')}")
    print(f"Source     : {summary.get('source')}")
    print(f"Passed     : {summary['passed']}/{summary['total']}")
    print(f"Failed     : {summary['failed']}")
    for item in summary["results"]:
        status = "PASS" if item["passed"] else "FAIL"
        print(f"- {status} {item['test_name']}: {item['details']}")
    print(f"Report File: {summary['report_file']}")

    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
