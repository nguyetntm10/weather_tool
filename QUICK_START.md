# Quick Start - Weather Tools

Use this file after setup is already complete.
If this is your first time opening the project, start with [INSTALLATION.md](INSTALLATION.md).

1. Run the interactive app:
   python main.py

2. Common menu paths:
   - 1 Run one live collection now
   - 2 Start the hourly scheduler
   - 6 Run the built-in API test summary

3. Direct non-interactive command:
   python -m src.api_test_runner

4. Output folders:
   - data/raw          raw forecast JSON
   - data/processed    processed CSV
   - data/reports      TXT, HTML, JSON reports
   - logs              application logs

5. Common config change:
   Edit config/config.py and change LOCATION if you want a different city.