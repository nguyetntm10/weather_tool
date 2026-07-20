"""
Data Processor Module
Processes, validates, and converts weather data
"""

import logging
from typing import Dict, List, Optional
import re

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.config import TEMP_TOLERANCE

logger = logging.getLogger(__name__)


class DataProcessor:
    """Process and validate weather data"""
    
    def __init__(self):
        self.processed_data = []
        self.validation_errors = []
    
    def process_weather_data(self, raw_data: List[Dict]) -> List[Dict]:
        """Process raw scraped data"""
        self.processed_data = []
        
        for day_data in raw_data:
            processed_day = self._process_single_day(day_data)
            if processed_day:
                self.processed_data.append(processed_day)
        
        logger.info(f"Processed {len(self.processed_data)} days of data")
        return self.processed_data
    
    def _process_single_day(self, day_data: Dict) -> Optional[Dict]:
        """Process single day data"""
        try:
            raw_day = day_data.get("day", {})
            raw_night = day_data.get("night", {})
            processed = {
                "date": day_data.get("date", "Unknown"),
                "day_index": day_data.get("day_index", 0),
                "day": {
                    "hi_temperature_f": raw_day.get("hi_temperature_f"),
                    "hi_temperature_c": raw_day.get("hi_temperature_c"),
                    "condition": raw_day.get("condition", "Unknown"),
                    "long_phrase": raw_day.get("long_phrase", ""),
                    "realfeel_f": raw_day.get("realfeel_f"),
                    "morning": self._process_period(raw_day.get("morning", {})),
                    "afternoon": self._process_period(raw_day.get("afternoon", {})),
                },
                "night": {
                    "lo_temperature_f": raw_night.get("lo_temperature_f"),
                    "lo_temperature_c": raw_night.get("lo_temperature_c"),
                    "condition": raw_night.get("condition", "Unknown"),
                    "long_phrase": raw_night.get("long_phrase", ""),
                    "realfeel_f": raw_night.get("realfeel_f"),
                    "evening": self._process_period(raw_night.get("evening", {})),
                    "overnight": self._process_period(raw_night.get("overnight", {})),
                },
            }
            return processed
        except Exception as e:
            logger.error(f"Error processing day data: {e}")
            return None
    
    def _process_period(self, period_data: Dict) -> Dict:
        """Process data for a time period"""
        processed = {
            "temperature_f": period_data.get("temperature_f"),
            "temperature_c": period_data.get("temperature_c"),
            "condition": period_data.get("condition", "Unknown"),
            "long_phrase": period_data.get("long_phrase", ""),
            "realfeel_f": period_data.get("realfeel_f"),
            "humidity": period_data.get("humidity")
        }
        
        # Convert F to C if only F is available
        if processed["temperature_f"] is not None and processed["temperature_c"] is None:
            processed["temperature_c"] = self.fahrenheit_to_celsius(processed["temperature_f"])
        
        # Convert C to F if only C is available
        if processed["temperature_c"] is not None and processed["temperature_f"] is None:
            processed["temperature_f"] = self.celsius_to_fahrenheit(processed["temperature_c"])
        
        return processed
    
    @staticmethod
    def fahrenheit_to_celsius(fahrenheit: float) -> float:
        """Convert Fahrenheit to Celsius"""
        return round((fahrenheit - 32) * 5 / 9, 1)
    
    @staticmethod
    def celsius_to_fahrenheit(celsius: float) -> float:
        """Convert Celsius to Fahrenheit"""
        return round((celsius * 9 / 5) + 32, 1)
    
    def validate_temperature_conversion(self) -> Dict:
        """Validate F/C temperature conversion"""
        validation_report = {
            "total_checked": 0,
            "valid_conversions": 0,
            "invalid_conversions": 0,
            "errors": []
        }
        
        for day in self.processed_data:
            for block_name, sub_periods in (("day", ["morning", "afternoon"]), ("night", ["evening", "overnight"])):
                block = day.get(block_name, {})
                for period_name in sub_periods:
                    period = block.get(period_name, {})
                    temp_f = period.get("temperature_f")
                    temp_c = period.get("temperature_c")

                    if temp_f is not None and temp_c is not None:
                        validation_report["total_checked"] += 1

                        expected_c = self.fahrenheit_to_celsius(temp_f)

                        if abs(expected_c - temp_c) <= TEMP_TOLERANCE:
                            validation_report["valid_conversions"] += 1
                        else:
                            validation_report["invalid_conversions"] += 1
                            error = {
                                "date": day.get("date"),
                                "period": f"{block_name}/{period_name}",
                                "temp_f": temp_f,
                                "temp_c": temp_c,
                                "expected_c": expected_c,
                                "difference": abs(expected_c - temp_c)
                            }
                            validation_report["errors"].append(error)
                            logger.warning(f"Temperature conversion error: {error}")
        
        logger.info(f"Validation report: {validation_report['total_checked']} checked, "
                   f"{validation_report['valid_conversions']} valid, "
                   f"{validation_report['invalid_conversions']} invalid")
        
        return validation_report
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        # Remove extra whitespace
        text = " ".join(text.split())
        # Capitalize first letter
        return text.capitalize()
    
    def extract_numeric_value(self, text: str) -> Optional[float]:
        """Extract numeric value from text"""
        match = re.search(r"(\d+\.?\d*)", text)
        return float(match.group(1)) if match else None
    
    def extract_temperature(self, text: str) -> Optional[Dict]:
        """Extract temperature value and unit"""
        match = re.search(r"(\d+)°?([FC])", text)
        if match:
            return {
                "value": int(match.group(1)),
                "unit": match.group(2)
            }
        return None
    
    def get_statistics(self) -> Dict:
        """Calculate statistics from processed data"""
        temps_f = []
        temps_c = []
        conditions = {}
        humidity_values = []
        
        for day in self.processed_data:
            for block_name, sub_periods in (("day", ["morning", "afternoon"]), ("night", ["evening", "overnight"])):
                block = day.get(block_name, {})
                for period_name in sub_periods:
                    period = block.get(period_name, {})

                    if period.get("temperature_f") is not None:
                        temps_f.append(period["temperature_f"])
                    if period.get("temperature_c") is not None:
                        temps_c.append(period["temperature_c"])
                    if period.get("humidity") is not None:
                        humidity_values.append(period["humidity"])

                    condition = period.get("condition", "Unknown")
                    conditions[condition] = conditions.get(condition, 0) + 1
        
        stats = {
            "avg_temp_f": round(sum(temps_f) / len(temps_f), 1) if temps_f else None,
            "avg_temp_c": round(sum(temps_c) / len(temps_c), 1) if temps_c else None,
            "max_temp_f": max(temps_f) if temps_f else None,
            "min_temp_f": min(temps_f) if temps_f else None,
            "max_temp_c": max(temps_c) if temps_c else None,
            "min_temp_c": min(temps_c) if temps_c else None,
            "avg_humidity": round(sum(humidity_values) / len(humidity_values), 1) if humidity_values else None,
            "most_common_condition": max(conditions, key=conditions.get) if conditions else "Unknown",
            "condition_distribution": conditions
        }
        
        logger.info(f"Statistics: Avg Temp F={stats['avg_temp_f']}, "
                   f"Avg Temp C={stats['avg_temp_c']}, "
                   f"Most common: {stats['most_common_condition']}")
        
        return stats


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    processor = DataProcessor()
    
    # Sample data for testing
    sample_data = [
        {
            "date": "Thursday, November 8",
            "day_index": 1,
            "morning": {
                "temperature_f": 88,
                "temperature_c": 31,
                "condition": "Cloudy",
                "realfeel_f": 101,
                "humidity": 70
            },
            "afternoon": {},
            "evening": {},
            "overnight": {}
        }
    ]
    
    processed = processor.process_weather_data(sample_data)
    print(f"Processed: {len(processed)} days")
    
    validation = processor.validate_temperature_conversion()
    print(f"Validation: {validation}")
