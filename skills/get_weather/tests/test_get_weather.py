import datetime

import pytest
import requests

import skill
from skill import get_weather

TODAY = datetime.date(2026, 12, 17)

GEOCODING = {"results": [{"id": 2996944, "name": "Lyon", "latitude": 45.74906, "longitude": 4.84789,
                          "country": "France", "admin1": "Auvergne-Rhône-Alpes"}]}

FORECAST = {
    "latitude": 45.755363, "longitude": 4.852546, "timezone": "Europe/Paris",
    "current_units": {"temperature_2m": "°C", "weather_code": "wmo code", "wind_speed_10m": "km/h"},
    "current": {"time": "2026-12-17T19:15", "interval": 900, "temperature_2m": 11.9,
                "weather_code": 3, "wind_speed_10m": 6.6, "precipitation": 0.0},
    "daily_units": {"time": "iso8601", "temperature_2m_max": "°C", "temperature_2m_min": "°C",
                    "precipitation_sum": "mm", "precipitation_probability_max": "%",
                    "wind_speed_10m_max": "km/h"},
    "daily": {"time": ["2026-12-16", "2026-12-17", "2026-12-18"], "weather_code": [51, 80, 61],
              "temperature_2m_max": [14.1, 14.3, 12.2], "temperature_2m_min": [2.5, 9.1, 8.8],
              "precipitation_sum": [0.0, 0.0, 5.7], "precipitation_probability_max": [0, 10, 80],
              "wind_speed_10m_max": [24.6, 21.0, 16.2]},
}


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload, self.status = payload, status

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError(f"{self.status}")

    def json(self):
        return self.payload


@pytest.fixture
def calls(monkeypatch):
    log = []

    def fake_get(url, params=None, timeout=None):
        log.append((url, params))
        return FakeResponse(GEOCODING if url == skill.GEOCODING_URL else FORECAST)

    monkeypatch.setattr(skill.requests, 'get', fake_get)
    return log


def test_parsing_and_shape(calls):
    r = get_weather('Lyon', (datetime.date(2026, 12, 16), datetime.date(2026, 12, 18)), today=TODAY)
    assert r['place'] == 'Lyon, Auvergne-Rhône-Alpes, France'
    assert [d['date'] for d in r['days']] == ['2026-12-16', '2026-12-17', '2026-12-18']
    assert [d['weekday'] for d in r['days']] == ['wednesday', 'thursday', 'friday']
    d = r['days'][2]
    assert d['summary'] == 'light rain'
    assert (d['temp_min'], d['temp_max'], d['precipitation']) == (8.8, 12.2, 5.7)
    assert d['precipitation_probability_percent'] == 80
    assert d['wind'] == 'light breeze'
    assert r['units'] == {'temperature': '°C', 'precipitation': 'mm', 'wind': 'km/h'}


def test_current_when_today_in_period(calls):
    r = get_weather('Lyon', (datetime.date(2026, 12, 16), datetime.date(2026, 12, 18)), today=TODAY)
    assert r['current']['summary'] == 'overcast'
    assert r['current']['temperature'] == 11.9
    assert r['current']['weekday'] == 'thursday'
    assert r['current']['wind_label'] == 'calm wind'
    assert 'current' in calls[1][1]


def test_default_is_today(calls):
    get_weather('Lyon', today=TODAY)
    params = calls[1][1]
    assert params['start_date'] == params['end_date'] == '2026-12-17'


def test_no_current_for_other_days(calls, monkeypatch):
    payload = {**FORECAST}
    payload.pop('current')
    monkeypatch.setattr(skill.requests, 'get',
                        lambda url, params=None, timeout=None:
                        FakeResponse(GEOCODING if url == skill.GEOCODING_URL else payload))
    day = datetime.date(2026, 12, 20)
    r = get_weather('Lyon', (day, day), today=TODAY)
    assert 'current' not in r


def test_imperial_params(calls):
    get_weather('Lyon', units='imperial', today=TODAY)
    p = calls[1][1]
    assert p['temperature_unit'] == 'fahrenheit' and p['wind_speed_unit'] == 'mph'


def test_place_not_found(monkeypatch):
    monkeypatch.setattr(skill.requests, 'get', lambda *a, **k: FakeResponse({"generationtime_ms": 0.5}))
    with pytest.raises(ValueError, match='place not found'):
        get_weather('Zzzzqx', today=TODAY)


def test_empty_place():
    with pytest.raises(ValueError, match='place is empty'):
        get_weather('  ', today=TODAY)


def test_reversed_period():
    with pytest.raises(ValueError, match='reversed'):
        get_weather('Lyon', (datetime.date(2026, 12, 20), datetime.date(2026, 12, 18)), today=TODAY)


def test_too_far_in_future():
    day = datetime.date(2027, 1, 2)
    with pytest.raises(ValueError, match='no forecast yet after 2027-01-02'):
        get_weather('Lyon', (day, datetime.date(2027, 1, 3)), today=TODAY)


def test_too_far_in_past():
    with pytest.raises(ValueError, match='no data before 2026-09-16'):
        get_weather('Lyon', (datetime.date(2026, 9, 1), datetime.date(2026, 9, 2)), today=TODAY)


def test_period_too_long():
    with pytest.raises(ValueError, match='too long'):
        get_weather('Lyon', (datetime.date(2026, 12, 1), datetime.date(2026, 12, 25)), today=TODAY)


def test_service_down(monkeypatch):
    def boom(*a, **k):
        raise requests.ConnectionError('down')
    monkeypatch.setattr(skill.requests, 'get', boom)
    with pytest.raises(RuntimeError, match='unavailable'):
        get_weather('Lyon', today=TODAY)
