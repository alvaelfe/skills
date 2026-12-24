import json

from skill import display, SKY

ICONS = {'sun', 'moon', 'partly', 'cloud', 'fog', 'drizzle', 'rain', 'snow', 'storm', 'wind', 'drop',
         'temperature', 'clock', 'calendar', 'place', 'star', 'check', 'alert', 'info'}

RESULT = {
    'place': 'Lyon, Auvergne-Rhône-Alpes, France',
    'units': {'temperature': '°C', 'precipitation': 'mm', 'wind': 'km/h'},
    'days': [
        {'date': '2026-12-17', 'weekday': 'thursday', 'summary': 'light showers', 'temp_min': 9.1,
         'temp_max': 14.3, 'precipitation': 0.0, 'precipitation_probability_percent': 10,
         'wind_max': 21.0, 'wind': 'light breeze'},
        {'date': '2026-12-18', 'weekday': 'friday', 'summary': 'light rain', 'temp_min': 8.8,
         'temp_max': 12.2, 'precipitation': 5.7, 'precipitation_probability_percent': 80,
         'wind_max': 16.2, 'wind': 'light breeze'},
    ],
    'current': {'date': '2026-12-17', 'weekday': 'thursday', 'time': '2026-12-17T19:15',
                'summary': 'overcast', 'temperature': 11.9, 'precipitation': 0.0, 'wind': 6.6,
                'wind_label': 'calm wind'},
}


def tiles(view):
    return next(b for b in view['blocks'] if b['type'] == 'tiles')['tiles']


def test_french():
    view = display(RESULT, lang='fr')
    assert view['title'].startswith('Lyon')
    t = tiles(view)
    assert t[0] == {'title': 'jeudi', 'value': '14.3°', 'detail': '9.1° · 10 %', 'icon': 'rain',
                    'alt': 'averses légères'}
    assert t[1]['title'] == 'vendredi' and t[1]['detail'] == '8.8° · 80 %'
    facts = view['blocks'][0]
    assert facts['type'] == 'facts'
    assert facts['facts'][0] == {'label': 'Maintenant', 'values': ['couvert', '11.9°']}
    assert facts['facts'][1]['values'] == ['vent calme · 6.6 km/h']
    assert view['summary'] == 'Lyon, Auvergne-Rhône-Alpes, France · 17/12 → 18/12'


def test_english():
    view = display(RESULT, lang='en')
    t = tiles(view)
    assert t[0]['title'] == 'thursday' and t[0]['alt'] == 'light showers'
    assert view['blocks'][0]['facts'][0] == {'label': 'Now', 'values': ['overcast', '11.9°']}
    assert view['summary'].endswith('12/17 → 12/18')


def test_valid_view():
    for lang in ('fr', 'en'):
        view = display(RESULT, lang=lang)
        assert len(json.dumps(view)) < 16384
        assert set(view) <= {'title', 'blocks', 'summary'}
        for tile in tiles(view):
            assert tile['icon'] in ICONS and tile['alt']
    assert {icon for icon, _ in SKY.values()} <= ICONS


def test_missing_values():
    result = {'place': 'Lyon', 'days': [{'date': '2026-12-20', 'weekday': 'sunday', 'summary': None,
                                         'temp_min': None, 'temp_max': None,
                                         'precipitation_probability_percent': None}]}
    t = tiles(display(result, lang='fr'))
    assert t == [{'title': 'dimanche', 'value': '', 'detail': ''}]


def test_unknown_sky_has_no_icon():
    result = {'place': 'Lyon', 'days': [{'date': '2026-12-20', 'weekday': 'sunday', 'summary': 'unknown',
                                         'temp_min': 1, 'temp_max': 3}]}
    t = tiles(display(result, lang='en'))[0]
    assert 'icon' not in t and t['value'] == '3°'


def test_no_current():
    result = {k: v for k, v in RESULT.items() if k != 'current'}
    assert [b['type'] for b in display(result)['blocks']] == ['tiles']


def test_empty_result():
    assert display({'place': 'Lyon', 'days': []}) is None


def test_sixteen_days_fits():
    result = {**RESULT, 'days': RESULT['days'] * 8}
    assert len(json.dumps(display(result, lang='fr'))) < 16384
