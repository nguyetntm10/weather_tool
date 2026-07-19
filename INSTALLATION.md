# Installation Guide - Weather Tools

Use this file for one-time setup only.
After setup is done, switch to [QUICK_START.md](QUICK_START.md).

Prerequisites:
- Python 3.10+
- Internet connection for live API calls
- Free AccuWeather API key (https://developer.accuweather.com)

Setup:
1. python -m venv .venv
2. Activate virtual environment
   - PowerShell: .\\.venv\\Scripts\\Activate.ps1
   - CMD: .venv\\Scripts\\activate.bat
3. pip install -r requirements.txt
4. Set the AccuWeather API key as an environment variable
   - PowerShell (persistent): setx ACCUWEATHER_API_KEY "your_key_here"  (then open a new shell)
   - PowerShell (this session): $env:ACCUWEATHER_API_KEY = "your_key_here"
   - CMD: set ACCUWEATHER_API_KEY=your_key_here
5. Confirm config/config.py contains WEATHER_PROVIDER = "accuweather_api"

Verify:
- python main.py
- or python -m src.api_test_runner

Notes:
- Browser drivers are not required in current API-first implementation.
- Provider is configured in config/config.py with WEATHER_PROVIDER; only "accuweather_api" is supported.
- Never commit the API key. It must be supplied via the ACCUWEATHER_API_KEY environment variable.