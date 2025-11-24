# Forecasted Weather Retriever

A lightweight utility for fetching and formatting hourly forecast data from the Open-Meteo API.

## Features

- Fetches hourly forecast data from Open-Meteo  
- Clean, structured formatting helpers  
- Simple, minimal API surface  
- Fully tested with `pytest`

---

## Installation

Create and activate a virtual environment (name is your choice):

```bash
python -m venv <env-name>
source <env-name>/bin/activate
```

Install development dependencies (if using `pip` and editable install):

```bash
python -m pip install -e '.[dev]'
```

Usage example
-------------

```python
from weather.api_client import fetch_weather_data, format_weather_forecast

data = fetch_weather_data(
	url="https://api.open-meteo.com/v1/forecast",
	latitude=-1.20353,
	longitude=36.7636,
	forecast_days=1,
)

format_weather_forecast(data)
```

Running tests
-------------

Activate your venv, then run:

```bash
python -m pytest
```


Project structure
------------------
```
src/
  weather/
    api_client.py      # main project helper
tests/
  test_api_client.py   # project tests (uses `pytest`)
```