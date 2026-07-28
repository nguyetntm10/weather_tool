"""
File Manager Module
Handles saving data to files (JSON, CSV)
"""

import logging
import json
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.config import (
    DATA_RAW_DIR, DATA_PROCESSED_DIR, SAVE_RAW_JSON, SAVE_PROCESSED_CSV, LOCATION
)
from config.constants import RAW_DATA_PATTERN, PROCESSED_DATA_PATTERN

logger = logging.getLogger(__name__)


class FileManager:
    """Manage file operations for weather data"""
    
    def __init__(self, location: str = LOCATION):
        self.location = location
        self.raw_dir = DATA_RAW_DIR
        self.processed_dir = DATA_PROCESSED_DIR
        
        # Create directories if not exist
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
    
    def get_timestamp_str(self) -> str:
        """Get current timestamp as string"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def save_raw_json(self, data: List[Dict], date_range: Optional[str] = None) -> Optional[str]:
        """Save raw scraped data as JSON"""
        if not SAVE_RAW_JSON:
            logger.info("Skipping JSON save (disabled in config)")
            return None
        
        try:
            timestamp = self.get_timestamp_str()
            filename = f"weather_{self.location.replace(' ', '_')}_{timestamp}.json"
            filepath = self.raw_dir / filename
            
            output_data = {
                "location": self.location,
                "date_range": date_range,
                "retrieved_at": datetime.now().isoformat(),
                "forecast_data": data
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Raw data saved to {filepath}")
            return str(filepath)
        
        except Exception as e:
            logger.error(f"Error saving raw JSON: {e}")
            return None
    
    def save_processed_csv(self, processed_data: List[Dict]) -> Optional[str]:
        """Save processed data as CSV"""
        if not SAVE_PROCESSED_CSV:
            logger.info("Skipping CSV save (disabled in config)")
            return None
        
        try:
            timestamp = self.get_timestamp_str()
            filename = f"weather_{self.location.replace(' ', '_')}_{timestamp}.csv"
            filepath = self.processed_dir / filename
            
            # Flatten data for CSV
            flattened_data = self._flatten_data(processed_data)
            
            if not flattened_data:
                logger.warning("No data to save as CSV")
                return None
            
            # Get headers from first row
            headers = flattened_data[0].keys()
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(flattened_data)
            
            logger.info(f"Processed data saved to {filepath}")
            return str(filepath)
        
        except Exception as e:
            logger.error(f"Error saving processed CSV: {e}")
            return None
    
    def _flatten_data(self, processed_data: List[Dict]) -> List[Dict]:
        """Flatten nested data structure for CSV"""
        flattened = []
        
        for day in processed_data:
            date = day.get("date", "Unknown")
            
            # Extract day periods (morning, afternoon)
            day_block = day.get("day", {})
            for period_name in ["morning", "afternoon"]:
                period = day_block.get(period_name, {})
                
                row = {
                    "date": date,
                    "period": period_name.capitalize(),
                    "temp_f": period.get("temperature_f"),
                    "temp_c": period.get("temperature_c"),
                    "condition": period.get("condition", "N/A"),
                    "realfeel_f": period.get("realfeel_f"),
                    "humidity": period.get("humidity")
                }
                flattened.append(row)
            
            # Extract night periods (evening, overnight)
            night_block = day.get("night", {})
            for period_name in ["evening", "overnight"]:
                period = night_block.get(period_name, {})
                
                row = {
                    "date": date,
                    "period": period_name.capitalize(),
                    "temp_f": period.get("temperature_f"),
                    "temp_c": period.get("temperature_c"),
                    "condition": period.get("condition", "N/A"),
                    "realfeel_f": period.get("realfeel_f"),
                    "humidity": period.get("humidity")
                }
                flattened.append(row)
        
        return flattened
    
    def get_latest_raw_file(self) -> Optional[Path]:
        """Get latest raw JSON file"""
        try:
            files = list(self.raw_dir.glob("*.json"))
            if files:
                return max(files, key=lambda p: p.stat().st_mtime)
        except Exception as e:
            logger.error(f"Error getting latest raw file: {e}")
        return None
    
    def get_latest_processed_file(self) -> Optional[Path]:
        """Get latest processed CSV file"""
        try:
            files = list(self.processed_dir.glob("*.csv"))
            if files:
                return max(files, key=lambda p: p.stat().st_mtime)
        except Exception as e:
            logger.error(f"Error getting latest processed file: {e}")
        return None
    
    def load_json_data(self, filepath: str) -> Optional[Dict]:
        """Load data from JSON file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Loaded data from {filepath}")
            return data
        except Exception as e:
            logger.error(f"Error loading JSON: {e}")
            return None
    
    def get_all_raw_files(self) -> List[Path]:
        """Get all raw JSON files"""
        try:
            return sorted(self.raw_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        except Exception as e:
            logger.error(f"Error getting raw files: {e}")
            return []
    
    def get_all_processed_files(self) -> List[Path]:
        """Get all processed CSV files"""
        try:
            return sorted(self.processed_dir.glob("*.csv"), key=lambda p: p.stat().st_mtime, reverse=True)
        except Exception as e:
            logger.error(f"Error getting processed files: {e}")
            return []
    
    def cleanup_old_files(self, days_to_keep: int = 7) -> int:
        """Delete files older than specified days"""
        from datetime import timedelta
        cutoff_time = datetime.now() - timedelta(days=days_to_keep)
        deleted_count = 0
        
        try:
            for directory in [self.raw_dir, self.processed_dir]:
                for file in directory.glob("*"):
                    if datetime.fromtimestamp(file.stat().st_mtime) < cutoff_time:
                        file.unlink()
                        deleted_count += 1
                        logger.info(f"Deleted old file: {file}")
        except Exception as e:
            logger.error(f"Error cleaning up old files: {e}")
        
        return deleted_count


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    fm = FileManager(LOCATION)
    
    # Sample data
    sample_data = [
        {
            "date": "Thursday, November 8",
            "period": "Morning",
            "temp_f": 88,
            "temp_c": 31,
            "condition": "Cloudy",
            "realfeel_f": 101,
            "humidity": 70
        }
    ]
    
    # Save as JSON
    json_file = fm.save_raw_json(sample_data, "November 8 - November 17")
    print(f"Saved JSON: {json_file}")
    
    # Save as CSV
    csv_file = fm.save_processed_csv(sample_data)
    print(f"Saved CSV: {csv_file}")
