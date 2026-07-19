# Weather Tools (API-First)

Simple weather automation project for interview demo.

## Goal

Collect 10-day weather data from the official AccuWeather REST API, validate core rules, save data and reports, and support hourly execution.

## What This Project Shows

- API-first test automation mindset
- Provider abstraction for easy source replacement
- Smoke, schema, and business-rule checks
- Hourly scheduling and report artifacts

## Documentation Map

- [INSTALLATION.md](INSTALLATION.md): one-time environment setup and API key configuration
- [QUICK_START.md](QUICK_START.md): fastest path to run the app after setup is done
- [TESTING_GUIDE.md](TESTING_GUIDE.md): manual verification and automated test commands
- [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md): code layout and major file responsibilities
- [START_HERE.txt](START_HERE.txt): short onboarding checklist

## Architecture

1. Provider layer

- [src/providers/base.py](src/providers/base.py): provider interface
- [src/providers/accuweather_api_provider.py](src/providers/accuweather_api_provider.py): AccuWeather REST API provider (only provider)
- [src/providers/factory.py](src/providers/factory.py): provider selector

1. Collection facade

- [src/weather_scraper.py](src/weather_scraper.py): stable entry point for scheduler/tests

1. Processing and reporting

- [src/data_processor.py](src/data_processor.py): conversion, validation, and stats
- [src/file_manager.py](src/file_manager.py): save JSON and CSV
- [src/report_generator.py](src/report_generator.py): TXT and HTML reports

1. Execution

- [scheduler.py](scheduler.py): hourly job runner
- [main.py](main.py): interactive menu
- [src/api_test_runner.py](src/api_test_runner.py): quick API demo runner

## Data Collected Per Day

- Date
- Morning, afternoon, evening, overnight
- Temperature in F and C
- Main condition
- RealFeel
- Humidity

## Typical Flow

1. Follow [INSTALLATION.md](INSTALLATION.md) once.
2. Run [QUICK_START.md](QUICK_START.md) for normal usage.
3. Use [TESTING_GUIDE.md](TESTING_GUIDE.md) when you want manual verification or automated test commands.

## Key Config

Edit [config/config.py](config/config.py):

- `LOCATION`
- `WEATHER_PROVIDER` must be `"accuweather_api"` (only supported value)
- `SCHEDULE_INTERVAL`
- `MIN_EXPECTED_DAYS_FOR_SMOKE`

Secret (do not put in `config/config.py`):

- `ACCUWEATHER_API_KEY` — must be exported as an environment variable

## Interview Pitch

"I designed this as an API-first QA automation project with a provider abstraction so we can swap data sources without rewriting the test flow. The live source is the official AccuWeather REST API, which matches what the accuweather.com website itself renders. The suite contains smoke, contract, and business validations (including Fahrenheit/Celsius cross-checks), generates machine-readable report artifacts, and supports hourly scheduling."
