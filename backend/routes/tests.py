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
