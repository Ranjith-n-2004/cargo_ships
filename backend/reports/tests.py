from types import SimpleNamespace

import pymupdf
from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from .scenario_pdf import ScenarioPDF


class ReportTests(SimpleTestCase):
    def report(self, rows, source='fleet', signed_in=True):
        request = APIRequestFactory().post('/api/reports/scenario-pdf/', {
            'rows': rows, 'source': source, 'context': 'Sample estimate',
        }, format='json')
        if signed_in:
            force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        return ScenarioPDF.as_view()(request)

    row = dict(label='VOY001', name='Demo Coastal', hours=11.67, fuel=8400,
               cost=672000, co2=25200, price=80, factor=3, fuelType='VLSFO')

    def test_pdf_totals_and_pagination(self):
        response = self.report([dict(self.row, label=f'Voyage {i}') for i in range(7)])
        self.assertEqual(response['Content-Type'], 'application/pdf')
        with pymupdf.open(stream=response.content, filetype='pdf') as document:
            self.assertEqual(len(document), 2)
            self.assertIn('4,704,000.00', document[0].get_text())
            self.assertIn('Voyage 6', document[1].get_text())

    def test_estimate_checks(self):
        self.assertEqual(self.report([self.row], signed_in=False).status_code, 401)
        self.assertEqual(self.report([]).status_code, 400)
        self.assertEqual(self.report([dict(self.row, cost=1)]).status_code, 400)
        response = self.report([self.row], source='voyage')
        with pymupdf.open(stream=response.content, filetype='pdf') as document:
            self.assertIn('XGBoost', document[0].get_text())
            self.assertIn('25,200.00', document[0].get_text())
