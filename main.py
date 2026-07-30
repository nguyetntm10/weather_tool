"""
Weather Tools - Main Entry Point
Weather forecast data collection and reporting system
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config.config import LOCATION, LOGS_DIR, LOG_LEVEL, LOG_FORMAT, WEATHER_PROVIDER
from scheduler import WeatherScheduler
from src.api_test_runner import ApiTestRunner


def setup_logging():
    """Setup logging configuration"""
    log_file = LOGS_DIR / "weather_app.log"
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(getattr(logging, LOG_LEVEL))
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    console_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    
    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def print_banner():
    """Print application banner"""
    banner = """
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                      🌤️  WEATHER TOOLS 🌤️                                 ║
║                   Weather Forecast Data Collection                         ║
║                      and Reporting System                                  ║
║                                                                            ║
║  Automated weather collection from a public API with validation reporting  ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""
    print(banner)
    print(f"  Active weather provider : {WEATHER_PROVIDER}")
    print(f"  Location                : {LOCATION}\n")


def print_menu():
    """Print main menu"""
    menu = """
╔════════════════════════════════════════════════════════════════════════════╗
║                          MAIN MENU                                         ║
╠════════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  1. Run weather collection once                                            ║
║  2. Start continuous scheduler (runs every 1 hour)                         ║
║  3. View latest data files                                                 ║
║  4. View latest reports                                                    ║
║  5. Show scheduler status                                                  ║
║  6. Run API tests (quick demo)                                             ║
║  7. Exit                                                                   ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""
    print(menu)


def run_api_tests(logger: logging.Logger):
    """Run API tests and print concise summary."""
    logger.info("User selected: Run API tests")
    print("\nRunning API test suite...")
    runner = ApiTestRunner(LOCATION)
    summary = runner.run_all()

    print("\n" + "=" * 80)
    print("API TEST SUMMARY")
    print("=" * 80)
    print(f"Location: {summary['location']}")
    print(f"Date Range: {summary.get('date_range')}")
    print(f"Source: {summary.get('source')}")
    print(f"Passed: {summary['passed']}/{summary['total']}")
    print(f"Failed: {summary['failed']}")
    print("Results:")
    for item in summary["results"]:
        status = "PASS" if item["passed"] else "FAIL"
        print(f"  - {status}: {item['test_name']} -> {item['details']}")
    print(f"Report: {summary['report_file']}")
    print()


def run_once(scheduler: WeatherScheduler, logger: logging.Logger):
    """Run one collection cycle"""
    logger.info("User selected: Run weather collection once")
    print("\nRunning weather collection...")
    scheduler.run_once()
    print("Collection completed.\n")


def start_scheduler(scheduler: WeatherScheduler, logger: logging.Logger):
    """Start continuous scheduler"""
    logger.info("User selected: Start continuous scheduler")
    print("\n⏳ Starting scheduler (runs every 1 hour)...")
    print("Press Ctrl+C to stop\n")
    scheduler.start(interval_minutes=60)
    try:
        scheduler.keep_alive()
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        scheduler.stop()
        logger.info("Scheduler stopped by user")


def view_data_files(logger: logging.Logger):
    """View latest data files"""
    from src.file_manager import FileManager
    
    logger.info("User selected: View latest data files")
    file_manager = FileManager(LOCATION)
    
    print("\n" + "="*80)
    print("LATEST DATA FILES")
    print("="*80 + "\n")
    
    raw_files = file_manager.get_all_raw_files()[:5]
    processed_files = file_manager.get_all_processed_files()[:5]
    
    print("📁 Latest Raw JSON Files (Raw Data):")
    if raw_files:
        for i, file in enumerate(raw_files, 1):
            size = file.stat().st_size / 1024  # KB
            print(f"   {i}. {file.name} ({size:.1f} KB)")
    else:
        print("   No raw files found")
    
    print("\n📊 Latest Processed CSV Files (Processed Data):")
    if processed_files:
        for i, file in enumerate(processed_files, 1):
            size = file.stat().st_size / 1024  # KB
            print(f"   {i}. {file.name} ({size:.1f} KB)")
    else:
        print("   No processed files found")
    
    print()


def view_reports(logger: logging.Logger):
    """View latest reports"""
    reports_dir = Path(__file__).parent / "data" / "reports"
    
    logger.info("User selected: View latest reports")
    
    print("\n" + "="*80)
    print("LATEST REPORTS")
    print("="*80 + "\n")
    
    if reports_dir.exists():
        txt_reports = sorted(reports_dir.glob("*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)[:5]
        html_reports = sorted(reports_dir.glob("*.html"), key=lambda p: p.stat().st_mtime, reverse=True)[:5]
        
        print("📄 Latest Text Reports:")
        if txt_reports:
            for i, file in enumerate(txt_reports, 1):
                size = file.stat().st_size / 1024  # KB
                print(f"   {i}. {file.name} ({size:.1f} KB)")
        else:
            print("   No text reports found")
        
        print("\n🌐 Latest HTML Reports:")
        if html_reports:
            for i, file in enumerate(html_reports, 1):
                size = file.stat().st_size / 1024  # KB
                print(f"   {i}. {file.name} ({size:.1f} KB)")
        else:
            print("   No HTML reports found")
    else:
        print("   Reports directory not found")
    
    print()


def show_status(scheduler: WeatherScheduler, logger: logging.Logger):
    """Show scheduler status"""
    logger.info("User selected: Show scheduler status")
    status = scheduler.get_status()
    
    print("\n" + "="*80)
    print("SCHEDULER STATUS")
    print("="*80 + "\n")
    
    print(f"✓ Is Running: {status['is_running']}")
    print(f"✓ Run Count: {status['run_count']}")
    print(f"✓ Last Run: {status['last_run_time']}")
    print(f"✓ Next Run: {status['next_run_time']}")
    print()


def main():
    """Main entry point"""
    # Setup logging
    logger = setup_logging()
    
    # Print banner
    print_banner()
    
    logger.info("="*80)
    logger.info("Weather Tools Application Started")
    logger.info(f"Location: {LOCATION}")
    logger.info(f"Start Time: {datetime.now()}")
    logger.info("="*80)
    
    # Create scheduler
    scheduler = WeatherScheduler(LOCATION)
    
    # Main loop
    while True:
        try:
            print_menu()
            choice = input("👉 Enter your choice (1-7): ").strip()
            
            if choice == "1":
                run_once(scheduler, logger)
            
            elif choice == "2":
                start_scheduler(scheduler, logger)
                break  # Exit main loop if scheduler started
            
            elif choice == "3":
                view_data_files(logger)
            
            elif choice == "4":
                view_reports(logger)
            
            elif choice == "5":
                show_status(scheduler, logger)
            
            elif choice == "6":
                run_api_tests(logger)

            elif choice == "7":
                logger.info("User exited application")
                print("\n👋 Thank you for using Weather Tools!")
                break
            
            else:
                print("❌ Invalid choice. Please try again.\n")
        
        except KeyboardInterrupt:
            logger.info("Application interrupted by user")
            print("\n\n👋 Thank you for using Weather Tools!")
            break
        
        except EOFError:
            logger.info("Input stream closed, exiting")
            print("\n👋 Thank you for using Weather Tools!")
            break
        
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)
            print(f"❌ Error: {e}\n")
    
    # Cleanup
    if scheduler.is_running:
        scheduler.stop()


if __name__ == "__main__":
    main()
