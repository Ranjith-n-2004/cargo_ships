from types import SimpleNamespace

from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from .views import DashboardView


class DashboardOperationalDataStateTests(TestCase):
    def test_empty_operational_metrics_are_marked_unavailable(self):
        request = APIRequestFactory().get('/api/dashboard/summary/')
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = DashboardView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['hasFuelPredictions'])
        self.assertFalse(response.data['hasAccountingRecords'])
        self.assertIsNone(response.data['currency'])

    def test_recorded_fuel_and_emissions_by_day(self):
        from django.utils import timezone
        from voyages.models import Voyage
        from vessels.models import Vessel
        from predictions.models import FuelPrediction
        from accounting.models import FuelAccounting
        vessel = Vessel.objects.create(vessel_id='V1', name='Example', vessel_type='General Cargo',
            deadweight_tonnage=2000, cargo_capacity=1000, max_draft=7, length=100, breadth=20,
            service_speed=12, fuel_type='VLSFO', sfoc=180, base_fuel_rate_kg_per_hour=500,
            aux_fuel_rate_kg_per_hour=40, operational_status='Active')
        now = timezone.now()
        voyage = Voyage.objects.create(voyage_id='VOY', vessel=vessel, origin_port='A', destination_port='B',
            departure_time=now, required_delivery_date=now + timezone.timedelta(days=1))
        for fuel in (100, 150):
            prediction = FuelPrediction.objects.create(vessel=vessel, voyage=voyage, scope='segment',
                model_used='test', predicted_fuel_kg=fuel, predicted_rate_kg_per_hour=fuel, estimated_duration_hours=1)
            FuelAccounting.objects.create(voyage=voyage, prediction=prediction, fuel_type='VLSFO',
                predicted_fuel_kg=fuel, fuel_price_per_kg=80, fuel_expenditure=fuel * 80,
                currency='INR', emission_factor=3, co2_emissions_kg=fuel * 3)
        request = APIRequestFactory().get('/api/dashboard/summary/')
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        data = DashboardView.as_view()(request).data
        self.assertEqual(data['fuelAnalytics'], [{'label': now.date().isoformat(), 'valueKg': 250}])
        self.assertEqual(data['emissionAnalytics'], [{'label': now.date().isoformat(), 'valueKg': 750}])
