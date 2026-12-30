"""Experimental segment-start weather for the voyage calculator."""
import json
import math
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from rest_framework.exceptions import ValidationError

ARCHIVE = settings.BASE_DIR.parent / 'data/processed/marine_weather/candidate_routes_historical_marine_weather.parquet'
MARINE = {
    prefix + field: (model + field.title(), unit)
    for prefix, model in [('wave_', 'Wave'), ('wind_wave_', 'WindWave'), ('swell_wave_', 'SwellWave')]
    for field, unit in [('height', 'm'), ('period', 's'), ('direction', '\u00b0')]
}
AIR = {
    'temperature_2m': ('Temperature2M', '\u00b0C'),
    'relative_humidity_2m': ('RelativeHumidity2M', '%'),
    'precipitation': ('Precipitation', 'mm'),
    'surface_pressure': ('SurfacePressure', 'hPa'),
    'wind_direction_10m': ('WindDirection10M', '\u00b0'),
    'wind_gusts_10m': ('WindGusts10M', 'm/s'),
    'shortwave_radiation': ('ShortwaveRadiation', 'W/m\u00b2'),
    'direct_radiation': ('DirectRadiation', 'W/m\u00b2'),
    'diffuse_radiation': ('DiffuseRadiation', 'W/m\u00b2'),
    'direct_normal_irradiance': ('DirectNormalIrradiance', 'W/m\u00b2'),
    'sunshine_duration': ('SunshineDuration', 's'),
    'weather_code': ('WeatherCode', 'wmo code'),
}


@lru_cache(maxsize=1)
def archive():
    return pd.read_parquet(ARCHIVE)


def route_origin(segment):
    data = archive()
    def match(endpoint, name):
        return data[(data.Endpoint == endpoint) & (data.Port_Name.str.casefold() == name.strip().casefold())]
    origin = match('ORIGIN', segment.origin_waypoint)
    destination = match('DESTINATION', segment.destination_waypoint)
    return origin[origin.Route_ID.isin(destination.Route_ID)]


def resolve(name):
    try:
        ports = ports_table()
        key = name.strip().casefold()
        matches = ports[(ports.Name.str.casefold() == key) |
                        ((ports.Country + ports.Location).str.casefold() == key)]
        if len(matches) == 1:
            row = matches.iloc[0]
            if math.isfinite(row.Latitude) and math.isfinite(row.Longitude):
                return row.Latitude, row.Longitude
    except (OSError, ValueError, KeyError, ImportError):
        pass
    raise ValidationError('Unknown or ambiguous departure waypoint. Use a unique port name or UN/LOCODE.')


@lru_cache(maxsize=1)
def ports_table():
    return pd.read_parquet(settings.BASE_DIR.parent / 'data/processed/ports/processed/maritime_ports.parquet')


def hourly(lat, lon, marine, day):
    fields = MARINE if marine else AIR
    key = f'voyage-weather:{lat:.5f}:{lon:.5f}:{marine}:{day}'
    data = cache.get(key)
    if data is None:
        url = 'https://marine-api.open-meteo.com/v1/marine' if marine else 'https://api.open-meteo.com/v1/forecast'
        params = dict(latitude=round(lat, 6), longitude=round(lon, 6), hourly=','.join(fields), forecast_days=8)
        if not marine:
            params.update(wind_speed_unit='ms', cell_selection='nearest')
        with urlopen(url + '?' + urlencode(params, safe=','), timeout=5) as response:
            data = json.load(response)
        cache.set(key, data, 1800)
    return data


def forecast(lat, lon, when):
    today = timezone.now().date()
    values = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [(fields, pool.submit(hourly, lat, lon, marine, today))
                for fields, marine in [(MARINE, True), (AIR, False)]]
        for fields, job in jobs:
            data = job.result()
            index = data['hourly']['time'].index(when.strftime('%Y-%m-%dT%H:00'))
            for key, (feature, unit) in fields.items():
                if data['hourly_units'][key].casefold() != unit.casefold():
                    raise ValidationError(f'Unexpected forecast unit for {key}.')
                reading = data['hourly'][key][index]
                if reading is not None and math.isfinite(reading):
                    values['Weather_' + feature] = float(reading)
    if 'Weather_WaveHeight' not in values:
        raise ValidationError('No wave forecast for this port and hour.')
    return values


def segment_weather(segment, start, mode):
    if mode == 'none':
        return {}, None
    when = start.replace(minute=0, second=0, microsecond=0)
    try:
        if mode == 'replay':
            origin = route_origin(segment)
            samples = origin[origin.Observation_Time_UTC.dt.hour == when.hour]
            if samples.empty or samples.Route_ID.nunique() != 1:
                raise ValidationError('No matching archived route. Choose forecast or no weather.')
            row = samples.sort_values('Observation_Time_UTC').iloc[-1]
            when = row.Observation_Time_UTC
            values = {'Weather_' + feature: float(row[key]) for key, (feature, _) in MARINE.items()}
            if not all(map(math.isfinite, values.values())):
                raise ValidationError('Incomplete archived weather.')
        else:
            if not 0 <= (when.date() - timezone.now().date()).days < 8:
                raise ValidationError('Outside the eight-day forecast window. Choose historical replay or no weather.')
            lat, lon = resolve(segment.origin_waypoint)
            values = forecast(lat, lon, when)
    except (OSError, HTTPException, ValueError, KeyError, IndexError, TypeError, ImportError) as exc:
        raise ValidationError('Weather unavailable for this segment. Retry or choose no weather.') from exc
    return values, dict(mode=mode, port=segment.origin_waypoint, time=when.isoformat(),
                        count=len(values), waveHeight=values['Weather_WaveHeight'],
                        temperature=values.get('Weather_Temperature2M'))
