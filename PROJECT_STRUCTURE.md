# Project Structure - Weather Tools

Current architecture is API-first.

This file describes code organization only.
For setup/run/test commands, use the other documents referenced from README.md.

Core folders:
- config: runtime configuration
- src: application modules and provider layer
- tests: integration test(s)
- data: raw, processed, and report artifacts
- logs: application logs

Key files:
- main.py: interactive CLI entry point
- scheduler.py: one-off and hourly scheduling flow
- src/weather_scraper.py: facade that calls provider factory
- src/providers/base.py: provider interface
- src/providers/accuweather_api_provider.py: live AccuWeather REST API provider (only provider)
- src/providers/factory.py: provider selector
- src/data_processor.py: normalization and F/C validation
- src/file_manager.py: JSON and CSV persistence
- src/report_generator.py: TXT and HTML reports
- src/api_test_runner.py: smoke, schema, business checks
- tests/test_accuweather_integration.py: opt-in live AccuWeather API test

Important config in config/config.py:
- LOCATION
- WEATHER_PROVIDER (must be "accuweather_api")
- FORECAST_DAYS
- SCHEDULE_INTERVAL
- TEMP_TOLERANCE

Required environment variable (never commit):
- ACCUWEATHER_API_KEY - get one at https://developer.accuweather.com