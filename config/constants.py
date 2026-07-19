"""Constants used by file output and report generation."""

# Report template
REPORT_TEMPLATE = """
================================================================================
                         WEATHER FORECAST REPORT
================================================================================
Generated At: {timestamp}
Location: {location}
Forecast Range: {date_range}
================================================================================

{summary}

================================================================================
                           DETAILED FORECAST
================================================================================
{detailed_forecast}

================================================================================
                           VALIDATION REPORT
================================================================================
{validation_report}

================================================================================
                              STATISTICS
================================================================================
Average Temperature (F): {avg_temp_f}°F
Average Temperature (C): {avg_temp_c}°C
Highest Temperature (F): {max_temp_f}°F ({max_temp_date})
Lowest Temperature (F): {min_temp_f}°F ({min_temp_date})

Most Common Condition: {common_condition}
================================================================================
"""

# Data file naming pattern
RAW_DATA_PATTERN = "weather_{location}_{timestamp}.json"
PROCESSED_DATA_PATTERN = "weather_{location}_{timestamp}.csv"
