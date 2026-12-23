import datetime

from typing import Annotated, Literal, Optional

import requests

GEOCODING_URL = 'https://geocoding-api.open-meteo.com/v1/search'
FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'
MAX_FUTURE_DAYS = 16
MAX_PAST_DAYS = 92
MAX_PERIOD_DAYS = 16
TIMEOUT = 10

# WMO weather codes -> short human label
WMO_LABELS = {
    0: 'clear sky', 1: 'mostly clear', 2: 'partly cloudy', 3: 'overcast',
    45: 'fog', 48: 'freezing fog',
    51: 'light drizzle', 53: 'drizzle', 55: 'heavy drizzle',
    56: 'light freezing drizzle', 57: 'freezing drizzle',
    61: 'light rain', 63: 'rain', 65: 'heavy rain',
    66: 'light freezing rain', 67: 'freezing rain',
    71: 'light snow', 73: 'snow', 75: 'heavy snow', 77: 'snow grains',
    80: 'light showers', 81: 'showers', 82: 'violent showers',
    85: 'light snow showers', 86: 'heavy snow showers',
    95: 'thunderstorm', 96: 'thunderstorm with hail', 99: 'violent thunderstorm with hail',
}

DAILY = ('weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,'
         'precipitation_probability_max,wind_speed_10m_max')
CURRENT = 'temperature_2m,weather_code,wind_speed_10m,precipitation'


def _label(code) -> Optional[str]:
    return WMO_LABELS.get(code, 'unknown') if code is not None else None


def _wind_label(speed, units: str) -> Optional[str]:
    if speed is None:
        return None
    kmh = speed * 1.609344 if units == 'imperial' else speed
    if kmh < 12:
        return 'calm wind'
    if kmh < 29:
        return 'light breeze'
    if kmh < 50:
        return 'windy'
    if kmh < 75:
        return 'strong wind'
    return 'storm-force wind'


def _get(url: str, params: dict) -> dict:
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as e:
        raise RuntimeError(f"weather service unavailable: {e}")


def _geocode(place: str) -> dict:
    data = _get(GEOCODING_URL, {'name': place, 'count': 1, 'language': 'en', 'format': 'json'})
    results = data.get('results') or []
    if not results:
        raise ValueError(f"place not found: {place!r} (try a city name, e.g. 'Lyon')")
    return results[0]


def get_weather(place: Annotated[str, "the city, e.g. 'Lyon'"],
                when: Annotated[Optional[tuple[datetime.date, datetime.date]],
                                "the day or the period, first and last days (today by default); "
                                "forecasts up to 16 days ahead, past days up to 92 days back"] = None,
                units: Literal['metric', 'imperial'] = 'metric',
                today: datetime.date = None) -> dict:
    """ The weather of `place`, day by day : the past days and the forecasts of the days to come """
    if not place or not place.strip():
        raise ValueError("place is empty: give a city, e.g. 'Lyon'")
    today = today or datetime.date.today()
    start, end = when if when else (today, today)
    if start > end:
        raise ValueError(f"the period is reversed: {start} is after {end}")
    if (end - start).days + 1 > MAX_PERIOD_DAYS:
        raise ValueError(f"period too long: at most {MAX_PERIOD_DAYS} days per call")
    last = today + datetime.timedelta(days=MAX_FUTURE_DAYS)
    first = today - datetime.timedelta(days=MAX_PAST_DAYS)
    if end > last:
        raise ValueError(f"no forecast yet after {last}")
    if start < first:
        raise ValueError(f"no data before {first}")

    loc = _geocode(place.strip())
    params = {
        'latitude': loc['latitude'], 'longitude': loc['longitude'],
        'daily': DAILY, 'timezone': 'auto',
        'start_date': start.isoformat(), 'end_date': end.isoformat(),
    }
    if start <= today <= end:
        params['current'] = CURRENT
    if units == 'imperial':
        params.update(temperature_unit='fahrenheit', wind_speed_unit='mph', precipitation_unit='inch')
    data = _get(FORECAST_URL, params)

    u = data.get('daily_units', {})
    daily = data.get('daily', {})
    days = []
    for i, iso in enumerate(daily.get('time', [])):
        def at(key):
            values = daily.get(key) or []
            return values[i] if i < len(values) else None
        day = datetime.date.fromisoformat(iso)
        wind = at('wind_speed_10m_max')
        days.append({
            'date': iso,
            'weekday': day.strftime('%A').lower(),
            'summary': _label(at('weather_code')),
            'temp_min': at('temperature_2m_min'),
            'temp_max': at('temperature_2m_max'),
            'precipitation': at('precipitation_sum'),
            'precipitation_probability_percent': at('precipitation_probability_max'),
            'wind_max': wind,
            'wind': _wind_label(wind, units),
        })

    result = {
        'place': ', '.join(p for p in (loc.get('name'), loc.get('admin1'), loc.get('country')) if p),
        'units': {
            'temperature': u.get('temperature_2m_max', '°F' if units == 'imperial' else '°C'),
            'precipitation': u.get('precipitation_sum', 'inch' if units == 'imperial' else 'mm'),
            'wind': u.get('wind_speed_10m_max', 'mph' if units == 'imperial' else 'km/h'),
        },
        'days': days,
    }
    current = data.get('current')
    if current and start <= today <= end:
        result['current'] = {
            'date': today.isoformat(),
            'weekday': today.strftime('%A').lower(),
            'time': current.get('time'),
            'summary': _label(current.get('weather_code')),
            'temperature': current.get('temperature_2m'),
            'precipitation': current.get('precipitation'),
            'wind': current.get('wind_speed_10m'),
            'wind_label': _wind_label(current.get('wind_speed_10m'), units),
        }
    return result
