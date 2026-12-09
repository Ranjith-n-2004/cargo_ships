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
