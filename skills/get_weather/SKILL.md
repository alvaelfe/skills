---
name: get_weather
description: Current weather and daily forecast (or recent past) for a place.
metadata:
  kind: native
  version: 2
  description_fr: La météo actuelle, les prévisions jour par jour (ou les jours passés) d'un lieu.
  entry: skill.py:get_weather
  display: skill.py:display
  examples:
    - Il fera beau demain à Lyon ?
    - Tu sais quel temps il fait chez moi ?
    - Il va pleuvoir ce week-end ?
    - C'était comment la météo samedi dernier à Paris ?
    - Je dois prendre un parapluie pour la semaine prochaine ?
  permissions:
    network: [geocoding-api.open-meteo.com, api.open-meteo.com]
    secrets: []
  dependencies: [requests>=2.31]
---
Weather from Open-Meteo (no API key), day by day: min/max temperature, rain, wind and a short
label of the sky ("light rain", "clear sky"…). Today also carries the current conditions.

Limits: forecasts up to 16 days after today, past days up to 92 days back, at most 16 days per call.
Daily details only (no hourly). Labels are in English: Alva says them in her own words.
`place` is a city (« Lyon », « Paris, France »): « chez moi » must be resolved by Alva first.
The side panel shows a tile per day (max temperature, then min and chance of rain) and, for today, a block of the current conditions.
