# 🌤️ Weather Tools - Interview Presentation

---

## **PART 1: PROJECT OVERVIEW**

---

**1. What is Weather Tools?**

**A QA Automation Project for Weather Forecasting Data Collection**

- **Source:** AccuWeather REST API (official, not web scraping)
- **Purpose:** Collect 10-day forecasts, validate accuracy, generate reports
- **Execution:** One-time fetch OR hourly scheduled collection
- **Output:** JSON (raw), CSV (processed), HTML/TXT (reports)

**Tech Stack:** Python 3.9+ | AccuWeather API | APScheduler | Pytest

**Key Skills:** API-first testing | Clean architecture | Data validation | Professional reporting

---

**2. Architecture Overview**

**System Architecture & Process Flow:**

```
┌─────────────────────────────────────────────────────────┐
│  main.py / scheduler.py (Entry points)                  │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│  WeatherScraper (Facade - hides complexity)             │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│  Provider Layer (Factory pattern)                       │
│  ├─ BaseForecastProvider (Abstract interface)           │
│  └─ AccuWeatherApiProvider (Implementation)             │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│  Processing & Validation                                │
│  ├─ DataProcessor (F/C validation)                      │
│  ├─ FileManager (JSON/CSV)                              │
│  └─ ReportGenerator (HTML/TXT)                          │
└─────────────────────────────────────────────────────────┘
```

**How It Works - 7 Steps:**
1. `main.py` or `scheduler.py` → Initiates API request
2. `WeatherScraper` (facade) → Coordinates process and hides API complexity
3. `BaseForecastProvider` + `AccuWeatherApiProvider` → Fetches 10-day forecast data
4. `DataProcessor` → Validates data (smoke tests, schema, F/C conversion, business rules)
5. `FileManager` → Saves raw JSON and processed CSV
6. `ReportGenerator` → Creates HTML and text reports
7. **Result:** Raw, processed, and formatted data ready for use
