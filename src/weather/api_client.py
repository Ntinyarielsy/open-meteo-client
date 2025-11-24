"""
Small helper to fetch weather data from the Open-Meteo API.

"""

from typing import Dict, Any, Optional, Iterable, List, Mapping
from datetime import datetime
import requests


def fetch_weather_data(
    url: str,
    latitude: float,
    longitude: float,
    hourly: Optional[Iterable[str]] = None,
    forecast_days: int = 3,
    timezone_param: str = "GMT",
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """
    Fetch hourly forecast data from the Open-Meteo API.

    Args:
        url: Base Open-Meteo API URL.
        latitude: Latitude of the location.
        longitude: Longitude of the location.
        hourly: List of hourly fields to fetch (default is common weather metrics).
        forecast_days: Number of days to fetch (default 3).
        timezone: Timezone for returned timestamps.
        timeout: Request timeout in seconds.

    Returns:
        Parsed JSON data as a dictionary.
    """
    
    if not url:
        raise ValueError("Provide a valid API URL")
    
    hourly = list(hourly or (
        "temperature_2m",
        "apparent_temperature",
        "relative_humidity_2m",
        "precipitation_probability",
        "weather_code",
        "rain",
        "wind_speed_10m",
        "uv_index",
        "cloud_cover",
        ))
    
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(hourly),
        "forecast_days": forecast_days,
        "timezone": timezone_param,
    }
    
    
    try:
        response = requests.get(url, params=params, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        return data
    except requests.HTTPError as e:
        raise RuntimeError(f"Failed to fetch weather data: {e}") from e
    except requests.RequestException as e:
        raise RuntimeError(f"Network error occurred: {e}") from e


def _parse_iso_time(t: str) -> datetime:
    """Accept timezones with trailing "Z" and offsets"""
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    return datetime.fromisoformat(t)


def _safe_get(arr: Optional[List[Any]], i: int) -> Any:
    """Return arr[i] safely, or None if out-of-bounds or invalid."""
    if not isinstance(arr, list):
        return None
    return arr[i] if 0 <= i < len(arr) else None


def parse_weather_forecast(weather_data: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """
    Parse weather API data into structured forecast list.

    Returns:
        List of dicts per timestamp with all relevant metrics.
    """
    hourly = weather_data.get("hourly", {})
    times = hourly.get("time", [])
    forecast_list = []

    weather_descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Foggy",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }

    for i, time_str in enumerate(times):
        try:
            time_obj = _parse_iso_time(time_str)
        except Exception:
            continue

        code = _safe_get(hourly.get("weather_code"), i)
        try:
            code_int = int(code) if code is not None else None
            description = weather_descriptions.get(code_int, f"Unknown ({code_int})") if code_int is not None else "N/A"
        except Exception:
            description = f"Unknown ({code})"

        forecast_list.append({
            "datetime": time_obj,
            "temperature": _safe_get(hourly.get("temperature_2m"), i),
            "apparent_temperature": _safe_get(hourly.get("apparent_temperature"), i),
            "humidity": _safe_get(hourly.get("relative_humidity_2m"), i),
            "precipitation_probability": _safe_get(hourly.get("precipitation_probability"), i),
            "rain": _safe_get(hourly.get("rain"), i),
            "wind_speed": _safe_get(hourly.get("wind_speed_10m"), i),
            "uv_index": _safe_get(hourly.get("uv_index"), i),
            "cloud_cover": _safe_get(hourly.get("cloud_cover"), i),
            "weather_description": description,
        })

    return forecast_list

def print_forecast(forecast_list: List[Dict[str, Any]]) -> None:
    """Print a human-friendly forecast from structured forecast list."""
    if not forecast_list:
        print("No forecast data available.")
        return

    current_day = None
    for item in forecast_list:
        day = item["datetime"].date()
        if day != current_day:
            if current_day is not None:
                print()
            print(f"\n📅 {day.strftime('%A, %B %d, %Y')}")
            print("-" * 70)
            current_day = day

        print(f"\n  🕐 {item['datetime'].strftime('%H:%M')}:")
        print(f"     Temperature: {item['temperature']}°C" if item['temperature'] is not None else "     Temperature: N/A")
        if item['apparent_temperature'] is not None:
            print(f"     Apparent Temperature: {item['apparent_temperature']}°C")
        print(f"     Humidity: {item['humidity']}%" if item['humidity'] is not None else "     Humidity: N/A")
        print(f"     Weather: {item['weather_description']}")
        print(f"     Rain: {item['rain']}mm" if item['rain'] is not None else "     Rain: N/A")
        print(f"     Precipitation probability: {item['precipitation_probability']}%" if item['precipitation_probability'] is not None else "     Precipitation probability: N/A")
        print(f"     Wind speed: {item['wind_speed']} km/h" if item['wind_speed'] is not None else "     Wind speed: N/A")
        print(f"     UV Index: {item['uv_index']}" if item['uv_index'] is not None else "     UV Index: N/A")
        print(f"     Cloud cover: {item['cloud_cover']}%" if item['cloud_cover'] is not None else "     Cloud cover: N/A")

         

if __name__ == "__main__":
    url = "https://api.open-meteo.com/v1/forecast"
    
    weather_data = fetch_weather_data(
        url=url,
        latitude=-1.20353,
        longitude=36.7636,
        forecast_days=3,
        
    )
    forecasted_data = parse_weather_forecast(weather_data)
    print_forecast(forecasted_data)