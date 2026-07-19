"""
Scheduler Module
Runs weather scraping at regular intervals
"""

import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.config import SCHEDULE_INTERVAL, LOCATION
from config.config import LOGS_DIR, REPORTS_DIR
from src.weather_scraper import WeatherScraper
from src.data_processor import DataProcessor
from src.file_manager import FileManager
from src.report_generator import ReportGenerator

logger = logging.getLogger(__name__)


class WeatherScheduler:
    """Schedule and manage weather data collection"""
    
    def __init__(self, location: str = LOCATION):
        self.location = location
        self.scheduler = BackgroundScheduler()
        self.job_id = None
        self.is_running = False
        self.last_run_time = None
        self.run_count = 0
    
    def scheduled_job(self) -> None:
        """The job to run on schedule"""
        try:
            logger.info(f"=== Starting scheduled weather collection (Run #{self.run_count + 1}) ===")
            self.run_count += 1
            
            # Step 1: Retrieve data using API-first provider
            logger.info("Step 1: Retrieving weather data from AccuWeather API...")
            scraper = WeatherScraper(self.location)
            raw_data = scraper.scrape_with_retry()
            date_range = scraper.date_range
            
            if not raw_data:
                logger.error("Failed to scrape weather data")
                return
            
            logger.info(f"Successfully retrieved {len(raw_data)} days of data")
            if scraper.source_url:
                logger.info(f"Source URL: {scraper.source_url}")
            
            # Step 2: Process data
            logger.info("Step 2: Processing and validating data...")
            processor = DataProcessor()
            processed_data = processor.process_weather_data(raw_data)
            validation_report = processor.validate_temperature_conversion()
            
            logger.info(f"Processed data - Valid: {validation_report['valid_conversions']}, "
                       f"Invalid: {validation_report['invalid_conversions']}")
            
            # Step 3: Save data
            logger.info("Step 3: Saving data to files...")
            file_manager = FileManager(self.location)
            json_file = file_manager.save_raw_json(raw_data, date_range)
            csv_file = file_manager.save_processed_csv(processed_data)
            
            logger.info(f"Data saved - JSON: {json_file}, CSV: {csv_file}")
            
            # Step 4: Generate reports
            logger.info("Step 4: Generating reports...")
            generator = ReportGenerator(processed_data, self.location, date_range or "Unknown")
            
            txt_report = generator.save_report_to_file(REPORTS_DIR)
            html_report = generator.save_html_report(REPORTS_DIR)
            
            logger.info(f"Reports generated - TXT: {txt_report}, HTML: {html_report}")
            
            self.last_run_time = datetime.now()
            logger.info("=== Scheduled job completed successfully ===\n")
        
        except Exception as e:
            logger.error(f"Error in scheduled job: {e}", exc_info=True)

    def start(self, interval_minutes: int = SCHEDULE_INTERVAL) -> None:
        """Start the scheduler"""
        try:
            logger.info(f"Starting scheduler - Job will run every {interval_minutes} minutes")
            
            # Add job
            trigger = IntervalTrigger(minutes=interval_minutes)
            self.job_id = self.scheduler.add_job(
                self.scheduled_job,
                trigger=trigger,
                id='weather_scraper_job',
                name='Weather Scraper Job',
                replace_existing=True
            )
            
            # Start scheduler
            self.scheduler.start()
            self.is_running = True
            
            logger.info("✓ Scheduler started successfully")
            logger.info("Run the scheduled job immediately...")
            self.scheduled_job()  # Run immediately first time
        
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}", exc_info=True)
    
    def stop(self) -> None:
        """Stop the scheduler"""
        try:
            if self.scheduler.running:
                self.scheduler.shutdown()
                self.is_running = False
                logger.info("✓ Scheduler stopped")
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}", exc_info=True)
    
    def get_status(self) -> dict:
        """Get scheduler status"""
        return {
            "is_running": self.is_running,
            "job_id": self.job_id,
            "run_count": self.run_count,
            "last_run_time": self.last_run_time,
            "next_run_time": self.scheduler.get_job(self.job_id).next_run_time if self.job_id and self.scheduler.running else None
        }
    
    def run_once(self) -> None:
        """Run the job once without scheduling"""
        logger.info("Running weather scrape once...")
        self.scheduled_job()
    
    def keep_alive(self) -> None:
        """Keep the scheduler alive (for testing)"""
        try:
            logger.info("Scheduler is running. Press Ctrl+C to stop.")
            while self.is_running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            self.stop()


# Example usage
if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOGS_DIR / 'scheduler.log'),
            logging.StreamHandler()
        ]
    )
    
    # Create and start scheduler
    scheduler = WeatherScheduler(LOCATION)
    
    # Run once for testing
    print("\n" + "="*80)
    print("RUNNING WEATHER SCHEDULER - Test Mode")
    print("="*80 + "\n")
    
    # Option 1: Run once
    scheduler.run_once()
    
    # Option 2: Start continuous scheduling (uncomment to use)
    # scheduler.start(interval_minutes=60)
    # scheduler.keep_alive()
