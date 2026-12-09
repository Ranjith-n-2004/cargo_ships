from django.test import TestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from types import SimpleNamespace

from .urls import BenchmarkView


class SavedResearchBenchmarkApiTests(TestCase):
    def test_saved_phase9_metrics_are_returned_as_simulated_with_missing_fields_uninvented(self):
        request = APIRequestFactory().get('/api/benchmarks/')
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = BenchmarkView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual({row['algorithm'] for row in response.data}, {'NSGA-II', 'GA', 'PSO', 'QIEA', 'MO-QPSO'})
        self.assertTrue(all(row['dataClassification'] == 'SIMULATED' for row in response.data))
        nsga = next(row for row in response.data if row['algorithm'] == 'NSGA-II')
        self.assertIsNone(nsga['runtimeSeconds'])
        self.assertIsNone(nsga['convergenceRate'])
        self.assertEqual(nsga['generationalProgress'], [])
