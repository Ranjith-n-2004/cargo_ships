from datetime import datetime, timezone
from decimal import Decimal

from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIRequestFactory, force_authenticate
from types import SimpleNamespace

from .services import AccountingReferenceError, calculate_fuel_accounting
from .urls import AccountingSummary


class FuelAccountingCalculationTests(SimpleTestCase):
    def test_uses_explicit_references_and_returns_provenance(self):
        result = calculate_fuel_accounting(
            100, "0.80", "3.2", currency="USD", fuel_type="VLSFO",
            price_unit="USD/kg_fuel", price_source="contract-42",
            emission_factor_unit="kgCO2/kg_fuel", emission_factor_source="factor-study-7",
            valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
            valid_until=datetime(2027, 1, 1, tzinfo=timezone.utc),
            applicable_at=datetime(2026, 6, 1, tzinfo=timezone.utc),
        )
        self.assertEqual(result["fuelExpenditure"], Decimal("80.00"))
        self.assertEqual(result["co2EmissionsKg"], Decimal("320.0"))
        self.assertEqual(result["provenance"]["priceSource"], "contract-42")

    def test_missing_sources_and_invalid_values_fail_closed(self):
        kwargs = dict(currency="USD", fuel_type="VLSFO", price_unit="USD/kg_fuel", price_source="source",
                      emission_factor_unit="kgCO2/kg_fuel", emission_factor_source="factor", valid_from=datetime(2026, 1, 1, tzinfo=timezone.utc),
                      valid_until=datetime(2027, 1, 1, tzinfo=timezone.utc),
                      applicable_at=datetime(2026, 6, 1, tzinfo=timezone.utc))
        with self.assertRaisesRegex(AccountingReferenceError, "sources and validity"):
            calculate_fuel_accounting(1, 2, 3, **{**kwargs, "price_source": ""})
        with self.assertRaisesRegex(AccountingReferenceError, "nonnegative"):
            calculate_fuel_accounting(-1, 2, 3, **kwargs)
        with self.assertRaisesRegex(AccountingReferenceError, "outside"):
            calculate_fuel_accounting(1, 2, 3, **{**kwargs, "applicable_at": datetime(2028, 1, 1, tzinfo=timezone.utc)})
        with self.assertRaisesRegex(AccountingReferenceError, "price_unit"):
            calculate_fuel_accounting(1, 2, 3, **{**kwargs, "price_unit": "USD/tonne"})


class AccountingApiEmptyStateTests(TestCase):
    def test_empty_summary_does_not_supply_a_default_currency_or_accounting_totals(self):
        request = APIRequestFactory().get('/api/accounting/summary/')
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = AccountingSummary.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data['hasRecords'])
        self.assertIsNone(response.data['currency'])
        self.assertEqual(response.data['totalFuelExpenditure'], 0)
