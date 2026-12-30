from types import SimpleNamespace

from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIRequestFactory, force_authenticate

from .models import SimulatedResearchRun
from .research_service import ResearchOptimizationError, run_research_optimization
from .urls import ResearchRunView, RunView


class ResearchAlgorithmIntegrationTests(SimpleTestCase):
    def test_all_original_phase9_algorithms_execute_and_return_valid_pareto_solutions(self):
        for algorithm in ("QIEA", "MO-QPSO", "NSGA-II", "GA", "PSO"):
            with self.subTest(algorithm=algorithm):
                result = run_research_optimization(
                    algorithm, population_size=4, max_iterations=2, random_seed=73
                )
                self.assertEqual(result["dataClassification"], "SIMULATED")
                self.assertFalse(result["operationalUse"])
                self.assertEqual(len(result["objectives"]), 4)
                self.assertGreater(len(result["solutions"]), 0)
                self.assertTrue(result["provenance"]["notebookValidationPassed"])
                self.assertEqual(result["provenance"]["actualObjectiveEvaluations"], 8)
                self.assertTrue(all(len(solution["assignments"]) == 6 for solution in result["solutions"]))

    def test_research_config_and_infeasible_algorithm_are_rejected(self):
        with self.assertRaisesRegex(ResearchOptimizationError, "not exceed 500"):
            run_research_optimization("QIEA", population_size=40, max_iterations=100)
        with self.assertRaisesRegex(ResearchOptimizationError, "Unsupported research algorithm"):
            run_research_optimization("LIVE", population_size=4, max_iterations=2)


class OptimizationApiSeparationTests(TestCase):
    def test_live_api_returns_blocked_without_creating_failed_operational_run(self):
        request = APIRequestFactory().post("/api/optimization/runs/", {}, format="json")
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = RunView.as_view()(request)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["code"], "LIVE_OPTIMIZATION_BLOCKED")
        self.assertEqual(SimulatedResearchRun.objects.count(), 0)

    def test_simulated_research_api_persists_separate_run_and_response_provenance(self):
        request = APIRequestFactory().post(
            "/api/optimization/research-runs/",
            {"algorithm": "MO-QPSO", "populationSize": 4, "maxIterations": 2, "randomSeed": 73},
            format="json",
        )
        force_authenticate(request, user=SimpleNamespace(is_authenticated=True))
        response = ResearchRunView.as_view()(request)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["dataClassification"], "SIMULATED")
        self.assertFalse(response.data["operationalUse"])
        self.assertEqual(response.data["provenance"]["datasetType"], "SIMULATED_PHASE_8_FLEET_DATA")
        self.assertEqual(SimulatedResearchRun.objects.count(), 1)
        self.assertEqual(response.data["objectives"], ["Fuel_kg", "CO2_kg", "Cost_INR", "Duration_hours"])

class RegisteredFleetSearchTests(SimpleTestCase):
    def test_search_handles_conflicts_tradeoffs_and_dominated_plans(self):
        from .fleet_search import qiea, moqpso
        # Missing choices represent overlapping assignments.
        scores = {(0, 1): (5, 15, 400, 10), (1, 0): (4, 12, 320, 12), (2, 0): (6, 18, 480, 12)}
        for search in (qiea, moqpso):
            run = search([3, 2], scores, 20261208)
            self.assertEqual(run.evaluations, 120)
            self.assertEqual(run.visited, set(scores))
            self.assertEqual(set(run.archive), {(0, 1), (1, 0)})
            self.assertEqual(run.archive, search([3, 2], scores, 20261208).archive)
            self.assertFalse(search([2, 2], {}, 1).archive)
