from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.exceptions import ValidationError

from .segment_weather import AIR, MARINE, forecast, segment_weather


class WeatherIntegrationTests(SimpleTestCase):
    segment = SimpleNamespace(origin_waypoint='Port Everglades', destination_waypoint='Nassau')
    start = datetime(2027, 3, 8, 10, tzinfo=timezone.utc)

    def test_route_replay(self):
        values, source = segment_weather(self.segment, self.start, 'replay')
        self.assertEqual(len(values), 9)
        self.assertEqual(source['time'], '2025-05-19T10:00:00+00:00')
        self.assertEqual(values['Weather_WaveHeight'], 0.22)

    def test_unavailable_forecast_never_uses_replay(self):
        with self.assertRaises(ValidationError):
            segment_weather(self.segment, self.start.replace(year=2001), 'forecast')

    def test_forecast_mapping(self):
        def sample(lat, lon, marine, day):
            fields = MARINE if marine else AIR
            return {'hourly': {'time': ['2027-03-08T10:00'], **{k: [1] for k in fields}},
                    'hourly_units': {k: unit for k, (_, unit) in fields.items()}}
        with patch('weather.segment_weather.hourly', side_effect=sample):
            values = forecast(26, -80, self.start)
        self.assertEqual(len(values), 21)
        self.assertEqual(values['Weather_WindGusts10M'], 1)
        self.assertNotIn('Weather_WindSpeed10M', values)
