from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory

from .urls import ResearchRouteSummary, RouteUnavailable


class RouteReadinessTests(SimpleTestCase):
    def test_operational_route_planning_fails_closed(self):
        request = APIRequestFactory().post('/api/routes/plan/', {}, format='json')
        response = RouteUnavailable.as_view()(request)
        self.assertEqual(response.status_code, 503)
        self.assertIn('No route was generated', response.data['detail'])

    def test_saved_candidate_is_explicitly_research_and_not_navigation_ready(self):
        request = APIRequestFactory().get('/api/routes/research-summary/')
        response = ResearchRouteSummary.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['dataClassification'], 'RESEARCH')
        self.assertFalse(response.data['operationallyValidated'])
        self.assertEqual(response.data['selectionStatus'], 'PROVISIONAL')
        self.assertIsNone(response.data['navigablePortToPortDistanceNm'])
        self.assertEqual(response.data['originPortAccessStatus'], 'LAND_INTERSECTION')

    def test_alternatives_match_saved_geometry(self):
        res = ResearchRouteSummary.as_view()(APIRequestFactory().get('/api/routes/research-summary/'))
        self.assertEqual(len(res.data['paths']), 5)
        selected = next(p for p in res.data['paths'] if p['number'] == res.data['selectedPath'])
        self.assertEqual(selected['landSamples'], 0)
        self.assertEqual(res.data['graphPathNodeCount'], 7)
        self.assertEqual(selected['points'][0], [26.0985, -79.9385])
        self.assertAlmostEqual(selected['distanceNm'], 177.086255, places=5)
        self.assertTrue(all(p['landSamples'] > 0 for p in res.data['paths'] if p != selected))

class SeaPreviewTests(SimpleTestCase):
    def request(self, origin, destination):
        from types import SimpleNamespace
        from rest_framework.test import force_authenticate
        from .preview import RoutePreview
        request = APIRequestFactory().get('/api/routes/preview/', dict(origin=origin, destination=destination))
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        return RoutePreview.as_view()(request)

    def test_examples_and_reverse(self):
        for a, b, expected in [('49030', '7640', 8567), ('7640', '49030', 8567), ('49480', '59970', 3786)]:
            result = self.request(a, b)
            self.assertEqual(result.status_code, 200)
            self.assertFalse(result.data['operationallyValidated'])
            self.assertAlmostEqual(result.data['distanceNm'], expected, delta=5)
            self.assertGreater(len(result.data['points']), 10)
            self.assertTrue(all(gap < 50 for gap in result.data['gapsNm']))

    def test_invalid_or_same_port(self):
        for dest in ['49030', 'missing', '']:
            self.assertEqual(self.request('49030', dest).status_code, 400)

    def test_date_line(self):
        from .preview import directory
        d = directory()
        start, end = [next(p['id'] for p in d.values() if p['name'] == name) for name in ('Shanghai', 'Los Angeles')]
        points = self.request(start, end).data['points']
        self.assertTrue(all(abs(a[1] - b[1]) < 180 for a, b in zip(points, points[1:])))
