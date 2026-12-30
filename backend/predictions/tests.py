import math
from types import SimpleNamespace

from django.test import SimpleTestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from .ml_services.exceptions import FeatureValidationError, ModelUnavailableError
from .ml_services.feature_builder import build_feature_frame
from .ml_services.fuel_prediction_service import predict_fuel_rate
from .ml_services.model_loader import get_model_metadata, load_mlp_preprocessing, load_model
from .ml_services.fuel_quantity import integrate_fuel_rate
from .ml_services.power_quality import classify_operational_power_quality
from .ml_services.readiness import get_fuel_prediction_readiness
from .urls import FuelPredictionView
from .views import FuelPredictionReadinessView
from datetime import datetime, timedelta, timezone


class FuelModelArtifactTests(SimpleTestCase):
    def test_research_evaluation_reproduces_phase_seven_report(self):
        from .evaluation import FuelEvaluationView
        request = APIRequestFactory().get("/api/predictions/fuel/evaluation/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = FuelEvaluationView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        pooled = response.data["metrics"][0]
        self.assertEqual(pooled["count"], 26087)
        self.assertAlmostEqual(pooled["rmse"], 0.05600668, places=6)
        self.assertAlmostEqual(pooled["mae"], 0.02954281, places=6)
        self.assertAlmostEqual(pooled["r2"], 0.99002785, places=6)
        self.assertEqual(len(response.data["examples"]), 3)

    def setUp(self):
        load_model.cache_clear()
        load_mlp_preprocessing.cache_clear()

    def tearDown(self):
        load_model.cache_clear()
        load_mlp_preprocessing.cache_clear()

    def test_qpso_xgboost_loads_with_deployment_schema(self):
        metadata = get_model_metadata("XGBoost")
        model = load_model("XGBoost")

        self.assertEqual(model.n_features_in_, 28)
        self.assertEqual(list(model.get_booster().feature_names), metadata["features"])
        self.assertEqual(metadata["target_unit"], "kg/s")

    def test_feature_builder_preserves_model_feature_order(self):
        names = get_model_metadata("XGBoost")["features"]
        inputs = {name: index + 1.0 for index, name in enumerate(reversed(names))}
        frame = build_feature_frame(inputs)

        self.assertEqual(list(frame.columns), names)
        self.assertEqual(frame.iloc[0][names[0]], float(len(names)))

    def test_missing_or_invalid_features_fail_validation(self):
        with self.assertRaisesRegex(FeatureValidationError, "Missing required model features"):
            build_feature_frame({})

        names = get_model_metadata("XGBoost")["features"]
        inputs = {name: 1.0 for name in names}
        inputs[names[0]] = float("nan")
        with self.assertRaisesRegex(FeatureValidationError, "finite numeric values"):
            build_feature_frame(inputs)

    def test_qpso_xgboost_inference_smoke_returns_rate_units(self):
        # A controlled schema fixture verifies artifact execution only, not model accuracy.
        names = get_model_metadata("XGBoost")["features"]
        result = predict_fuel_rate({name: 1.0 for name in names})

        self.assertEqual(result["targetUnit"], "kg/s")
        self.assertEqual(result["featureCount"], 28)
        self.assertTrue(math.isfinite(result["predictedRateKgPerSecond"]))
        self.assertGreaterEqual(result["predictedRateKgPerSecond"], 0)

    def test_deployment_schema_mlp_is_unavailable_without_matching_model(self):
        with self.assertRaisesRegex(ModelUnavailableError, "No trained MLP artifact is registered"):
            load_model("MLP")

    def test_mlp_preprocessing_artifacts_load_with_expected_dimensions(self):
        feature_pipeline, target_scaler = load_mlp_preprocessing()

        self.assertEqual(feature_pipeline.n_features_in_, 28)
        self.assertEqual(target_scaler.n_features_in_, 1)


class FuelPredictionApiReadinessTests(SimpleTestCase):
    def test_prediction_api_does_not_claim_success_while_readiness_is_blocked(self):
        request = APIRequestFactory().post("/api/predictions/fuel/", {}, format="json")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))

        response = FuelPredictionView.as_view()(request)

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["code"], "ML_INTEGRATION_PARTIALLY_COMPLETED")
        self.assertEqual(response.data["availableModels"], [])

    def test_authenticated_readiness_response_lists_blocked_schema(self):
        request = APIRequestFactory().get("/api/predictions/fuel/readiness/")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = FuelPredictionReadinessView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["predictionAvailable"])
        self.assertEqual(len(response.data["features"]), 28)


class OperationalFuelHelperTests(SimpleTestCase):
    def test_power_quality_gate_is_causal_and_matches_notebook_threshold(self):
        self.assertEqual(classify_operational_power_quality(150, 100), "ABRUPT_SHAFT_POWER_CHANGE")
        self.assertEqual(classify_operational_power_quality(149, 100), "NORMAL")
        self.assertEqual(classify_operational_power_quality(100), "INSUFFICIENT_POWER_HISTORY")
        self.assertEqual(classify_operational_power_quality(0, 100), "ZERO_SHAFT_POWER")

    def test_integrates_irregular_rate_samples_in_seconds_to_kg(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        quantity = integrate_fuel_rate([(start, 2), (start + timedelta(seconds=3), 4)], 5)
        self.assertEqual(quantity, 9)

    def test_integrator_rejects_duplicates_and_large_gaps(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        with self.assertRaisesRegex(FeatureValidationError, "strictly increasing"):
            integrate_fuel_rate([(start, 1), (start, 1)], 10)
        with self.assertRaisesRegex(FeatureValidationError, "exceeds"):
            integrate_fuel_rate([(start, 1), (start + timedelta(seconds=11), 1)], 10)

    def test_readiness_reports_all_schema_features_and_no_prediction_availability(self):
        readiness = get_fuel_prediction_readiness()
        self.assertEqual(len(readiness["features"]), 28)
        self.assertFalse(readiness["predictionAvailable"])
        self.assertEqual(readiness["status"], "blocked")

class ManualFuelTests(SimpleTestCase):
    def test_phase_7b(self):
        from .manual import ManualFuelView
        def run(**overrides):
            data = dict(shaftPowerW=15000000, depthM=100, bearingDeg=90, speedMps=12,
                        hours=10, price=80, factor=3)
            data.update(overrides)
            request = APIRequestFactory().post('/api/predictions/fuel/manual/', data, format='json')
            force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
            return ManualFuelView.as_view()(request)

        result = run().data
        self.assertAlmostEqual(result['rate'], 0.977472, places=6)
        self.assertAlmostEqual(result['fuel'], 35189.00299, places=2)
        self.assertEqual(result['cost'], result['fuel'] * 80)
        self.assertEqual(result['co2'], result['fuel'] * 3)
        self.assertFalse(result['operationalUse'])
        for invalid in [dict(hours=0), dict(shaftPowerW=0), dict(speedMps=-1),
                        dict(bearingDeg=361), dict(price='nan'), dict(factor=0)]:
            self.assertEqual(run(**invalid).status_code, 400)
