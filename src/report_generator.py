"""
Report Generator Module
Creates weather forecast summary reports
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.config import LOCATION
from config.constants import REPORT_TEMPLATE
from src.data_processor import DataProcessor

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate weather forecast reports"""
    
    def __init__(self, processed_data: List[Dict], location: str = LOCATION, date_range: str = "Unknown"):
        self.processed_data = processed_data
        self.location = location
        self.date_range = date_range
        self.processor = DataProcessor()
        self.processor.processed_data = processed_data
        self.statistics = None
        self.validation_report = None
    
    def generate_summary(self) -> str:
        """Generate summary section"""
        try:
            self.statistics = self.processor.get_statistics()
            
            summary = f"""
FORECAST SUMMARY
----------------
Location: {self.location}
Days Forecast: {len(self.processed_data)} days
Date Range: {self.date_range}

Average Temperature: {self.statistics['avg_temp_f']:.1f}°F ({self.statistics['avg_temp_c']:.1f}°C)
Highest Temperature: {self.statistics['max_temp_f']}°F on unknown date
Lowest Temperature: {self.statistics['min_temp_f']}°F on unknown date
Average Humidity: {self.statistics['avg_humidity']:.1f}%

Most Common Weather Condition: {self.statistics['most_common_condition']}

Weather Distribution:
"""
            for condition, count in self.statistics['condition_distribution'].items():
                summary += f"  - {condition}: {count} periods\n"
            
            return summary
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return "Error generating summary"
    
    def generate_detailed_forecast(self) -> str:
        """Generate detailed forecast section"""
        try:
            detailed = ""
            
            for day_index, day in enumerate(self.processed_data, 1):
                date = day.get("date", f"Day {day_index}")
                detailed += f"\n{'='*60}\nDAY {day_index}: {date}\n{'='*60}\n"
                
                for period_name in ["morning", "afternoon", "evening", "overnight"]:
                    period = day.get(period_name, {})
                    
                    if period and any(period.values()):  # Skip empty periods
                        temp_f = period.get("temperature_f", "N/A")
                        temp_c = period.get("temperature_c", "N/A")
                        condition = period.get("condition", "N/A")
                        realfeel = period.get("realfeel_f", "N/A")
                        humidity = period.get("humidity", "N/A")
                        
                        detailed += f"\n{period_name.upper()}:\n"
                        detailed += f"  Temperature: {temp_f}°F ({temp_c}°C)\n"
                        detailed += f"  Condition: {condition}\n"
                        detailed += f"  RealFeel: {realfeel}°F\n"
                        detailed += f"  Humidity: {humidity}%\n"
            
            return detailed
        except Exception as e:
            logger.error(f"Error generating detailed forecast: {e}")
            return "Error generating detailed forecast"
    
    def generate_validation_report(self) -> str:
        """Generate temperature validation report"""
        try:
            self.validation_report = self.processor.validate_temperature_conversion()
            
            validation = f"""
TEMPERATURE CONVERSION VALIDATION
----------------------------------
Total Checks: {self.validation_report['total_checked']}
Valid Conversions: {self.validation_report['valid_conversions']}
Invalid Conversions: {self.validation_report['invalid_conversions']}

"""
            
            if self.validation_report['errors']:
                validation += "Conversion Errors Found:\n"
                for error in self.validation_report['errors']:
                    validation += f"\n  Date: {error['date']}, Period: {error['period']}\n"
                    validation += f"    Reported F: {error['temp_f']}°F\n"
                    validation += f"    Reported C: {error['temp_c']}°C\n"
                    validation += f"    Expected C: {error['expected_c']}°C\n"
                    validation += f"    Difference: {error['difference']:.2f}°C\n"
            else:
                validation += "✓ All temperature conversions are valid!\n"
            
            return validation
        except Exception as e:
            logger.error(f"Error generating validation report: {e}")
            return "Error generating validation report"
    
    def generate_full_report(self) -> str:
        """Generate complete report"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            report = f"""
{'='*80}
                       WEATHER FORECAST REPORT
{'='*80}
Generated At: {timestamp}
Location: {self.location}
Forecast Range: {self.date_range}
{'='*80}

{self.generate_summary()}

{'='*80}
                         DETAILED FORECAST
{'='*80}
{self.generate_detailed_forecast()}

{'='*80}
                       TEMPERATURE VALIDATION
{'='*80}
{self.generate_validation_report()}

{'='*80}
                           END OF REPORT
{'='*80}
"""
            return report
        except Exception as e:
            logger.error(f"Error generating full report: {e}")
            return "Error generating full report"
    
    def save_report_to_file(self, output_dir: Path) -> Optional[str]:
        """Save report to text file"""
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{self.location.replace(' ', '_')}_{timestamp}.txt"
            filepath = output_dir / filename
            
            report_content = self.generate_full_report()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            logger.info(f"Report saved to {filepath}")
            return str(filepath)
        
        except Exception as e:
            logger.error(f"Error saving report to file: {e}")
            return None
    
    def generate_html_report(self) -> str:
        """Generate HTML formatted report"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Weather Forecast Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
        .container {{ background-color: white; padding: 20px; border-radius: 5px; }}
        h1 {{ color: #333; border-bottom: 2px solid #0066cc; padding-bottom: 10px; }}
        h2 {{ color: #0066cc; margin-top: 20px; }}
        .day {{ background-color: #f9f9f9; padding: 15px; margin: 10px 0; border-left: 4px solid #0066cc; }}
        .period {{ margin-left: 20px; padding: 10px; background-color: #fff; margin: 5px 0; }}
        .stat {{ display: inline-block; margin: 10px 20px; }}
        .error {{ color: red; }}
        .valid {{ color: green; }}
        table {{ border-collapse: collapse; width: 100%; margin-top: 10px; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #0066cc; color: white; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Weather Forecast Report</h1>
        <p><strong>Generated:</strong> {timestamp}</p>
        <p><strong>Location:</strong> {self.location}</p>
        <p><strong>Forecast Range:</strong> {self.date_range}</p>
        
        <h2>Summary</h2>
        {self._generate_html_summary()}
        
        <h2>Detailed Forecast</h2>
        {self._generate_html_detailed()}
        
        <h2>Temperature Validation</h2>
        {self._generate_html_validation()}
        
    </div>
</body>
</html>
"""
            return html
        except Exception as e:
            logger.error(f"Error generating HTML report: {e}")
            return "<html><body>Error generating HTML report</body></html>"
    
    def _generate_html_summary(self) -> str:
        """Generate HTML summary"""
        if not self.statistics:
            self.statistics = self.processor.get_statistics()
        
        html = f"""
        <div class="stat"><strong>Avg Temp:</strong> {self.statistics['avg_temp_f']}°F / {self.statistics['avg_temp_c']}°C</div>
        <div class="stat"><strong>Max Temp:</strong> {self.statistics['max_temp_f']}°F</div>
        <div class="stat"><strong>Min Temp:</strong> {self.statistics['min_temp_f']}°F</div>
        <div class="stat"><strong>Avg Humidity:</strong> {self.statistics['avg_humidity']}%</div>
        <div class="stat"><strong>Most Common:</strong> {self.statistics['most_common_condition']}</div>
"""
        return html
    
    def _generate_html_detailed(self) -> str:
        """Generate HTML detailed forecast"""
        html = ""
        for day_index, day in enumerate(self.processed_data, 1):
            date = day.get("date", f"Day {day_index}")
            html += f'<div class="day"><h3>Day {day_index}: {date}</h3>'
            
            for period_name in ["morning", "afternoon", "evening", "overnight"]:
                period = day.get(period_name, {})
                if period and any(period.values()):
                    temp_f = period.get("temperature_f", "N/A")
                    temp_c = period.get("temperature_c", "N/A")
                    condition = period.get("condition", "N/A")
                    humidity = period.get("humidity", "N/A")
                    
                    html += f"""
                    <div class="period">
                        <strong>{period_name.upper()}:</strong> 
                        {temp_f}°F ({temp_c}°C), 
                        {condition}, 
                        Humidity: {humidity}%
                    </div>
"""
            html += "</div>"
        
        return html
    
    def _generate_html_validation(self) -> str:
        """Generate HTML validation report"""
        if not self.validation_report:
            self.validation_report = self.processor.validate_temperature_conversion()
        
        html = f"""
        <p><strong>Total Checks:</strong> {self.validation_report['total_checked']}</p>
        <p><strong class="valid">Valid:</strong> {self.validation_report['valid_conversions']}</p>
        <p><strong class="error">Invalid:</strong> {self.validation_report['invalid_conversions']}</p>
"""
        
        if self.validation_report['errors']:
            html += '<table><tr><th>Date</th><th>Period</th><th>F</th><th>C</th><th>Expected C</th><th>Diff</th></tr>'
            for error in self.validation_report['errors']:
                html += f"""
                <tr>
                    <td>{error['date']}</td>
                    <td>{error['period']}</td>
                    <td>{error['temp_f']}</td>
                    <td>{error['temp_c']}</td>
                    <td>{error['expected_c']}</td>
                    <td class="error">{error['difference']:.2f}</td>
                </tr>
"""
            html += '</table>'
        else:
            html += '<p class="valid">✓ All temperature conversions are valid!</p>'
        
        return html
    
    def save_html_report(self, output_dir: Path) -> Optional[str]:
        """Save HTML report to file"""
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{self.location.replace(' ', '_')}_{timestamp}.html"
            filepath = output_dir / filename
            
            html_content = self.generate_html_report()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"HTML report saved to {filepath}")
            return str(filepath)
        
        except Exception as e:
            logger.error(f"Error saving HTML report: {e}")
            return None


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    sample_data = [
        {
            "date": "Thursday, November 8",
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
    
    generator = ReportGenerator(sample_data, LOCATION, "November 8 - November 17")
    report = generator.generate_full_report()
    print(report)
