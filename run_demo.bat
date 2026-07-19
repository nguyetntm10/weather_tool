@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0"

echo ==============================================================
echo Weather Tools - Interview Demo Runner
echo ==============================================================

echo [0/5] Checking required Python packages...
python -c "import requests, apscheduler" >nul 2>&1
if errorlevel 1 (
  echo Missing dependencies. Installing from requirements.txt...
  python -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Dependency installation failed.
    exit /b 1
  )
)

echo [1/5] Running one collection cycle...
python -c "from scheduler import WeatherScheduler; from config.config import LOCATION; WeatherScheduler(LOCATION).run_once()"
if errorlevel 1 (
  echo Collection step failed or blocked. Continue with API test demo...
) else (
  set DEMO_STATUS=PASSED
)

echo [2/5] Running API test runner...
python -m src.api_test_runner
if errorlevel 1 (
  echo API test runner found failures.
  set DEMO_STATUS=FAILED
)

echo [3/5] Running unit tests...
python -m unittest discover tests -v
if errorlevel 1 (
  echo Unit tests failed.
  set DEMO_STATUS=FAILED
)

echo [4/5] Locating latest API test report...
set LATEST_REPORT=
for /f "delims=" %%F in ('dir /b /o-d "data\reports\api_test_report_*.json" 2^>nul') do (
  set LATEST_REPORT=data\reports\%%F
  goto :report_found
)
:report_found

if defined LATEST_REPORT (
  echo Latest report: !LATEST_REPORT!
) else (
  echo No API test report found in data\reports.
)

echo [5/5] Demo result: !DEMO_STATUS!
echo ==============================================================

if /i "!DEMO_STATUS!"=="FAILED" (
  exit /b 1
)

exit /b 0
