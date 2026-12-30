from .fleet_scenario import FleetScenarioView
from django.urls import path
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import OptimizationRun, OptimizationSolution, SimulatedResearchRun
from .research_service import ResearchOptimizationError, run_research_optimization


def serialize_research_run(run):
    return {
        'id': str(run.id),
        'algorithm': run.algorithm,
        'status': run.status,
        'dataClassification': run.data_classification,
        'operationalUse': False,
        'createdAt': run.created_at.isoformat(),
        'inputConfiguration': run.input_configuration,
        'objectives': run.objective_names,
        'solutions': run.pareto_solutions,
        'provenance': run.provenance,
    }

class RunView(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        records=[]
        for run in OptimizationRun.objects.select_related('voyage').all():
            records.append({'id':str(run.id),'voyageId':str(run.voyage_id),'algorithm':run.algorithm,'status':run.status,
                'progressPercent':run.progress_percent,'createdAt':run.created_at.isoformat(),'completedAt':run.completed_at.isoformat() if run.completed_at else None,
                'bestFuelKg':float(run.best_fuel_kg) if run.best_fuel_kg is not None else None,
                'bestCo2Kg':float(run.best_co2_kg) if run.best_co2_kg is not None else None,
                'bestCost':float(run.best_cost) if run.best_cost is not None else None,
                'bestDurationHours':float(run.best_duration_hours) if run.best_duration_hours is not None else None,
                'currency':run.currency,'assignedVesselName':run.assigned_vessel_name,'summaryMessage':run.summary_message})
        return Response(records)
    def post(self,request):
        return Response({
            'code': 'LIVE_OPTIMIZATION_BLOCKED',
            'detail': 'Live optimization is unavailable until operational fuel, emissions, cost, route and feasibility inputs are verified. Use the separate research demo for explicitly simulated Phase 9 data.',
            'availableModels': [],
        }, status=503)


class ResearchRunView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        runs = SimulatedResearchRun.objects.order_by('-created_at')[:100]
        return Response([serialize_research_run(run) for run in runs])

    def post(self, request):
        algorithm = request.data.get('algorithm')
        try:
            result = run_research_optimization(
                algorithm=algorithm,
                population_size=request.data.get('populationSize', 12),
                max_iterations=request.data.get('maxIterations', 10),
                random_seed=request.data.get('randomSeed', 20261208),
            )
        except ResearchOptimizationError as exc:
            return Response({'code': 'RESEARCH_DEMO_INVALID', 'detail': str(exc)}, status=400)

        config = {
            'mode': 'SIMULATED',
            'populationSize': result['provenance']['populationSize'],
            'maxIterations': result['provenance']['maxIterations'],
            'randomSeed': result['provenance']['randomSeed'],
            'objectives': result['objectives'],
        }
        run = SimulatedResearchRun.objects.create(
            algorithm=algorithm,
            input_configuration=config,
            objective_names=result['objectives'],
            pareto_solutions=result['solutions'],
            provenance=result['provenance'],
        )
        return Response(serialize_research_run(run), status=201)
class ParetoView(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        run_id=request.query_params.get('run_id')
        qs=OptimizationSolution.objects.select_related('run','vessel').all()
        if run_id: qs=qs.filter(run_id=run_id)
        return Response([{'id':str(x.id),'runId':str(x.run_id),'solutionIndex':x.solution_index,'vesselId':str(x.vessel_id),
            'vesselName':x.vessel.name,'fuelConsumptionKg':float(x.fuel_consumption_kg),'co2EmissionsKg':float(x.co2_emissions_kg),
            'voyageCost':float(x.voyage_cost),'currency':x.currency,'durationHours':float(x.duration_hours),
            'feasible':x.feasible,'constraintNotes':x.constraint_notes,'isSelected':x.is_selected} for x in qs])
    def post(self,request,solution_id=None):
        if not solution_id: return Response({'detail':'No Pareto solution was generated.'},status=404)
        try:
            solution=OptimizationSolution.objects.select_related('run','vessel').get(id=solution_id)
        except OptimizationSolution.DoesNotExist:
            return Response({'detail':'No Pareto solution was generated.'},status=404)
        OptimizationSolution.objects.filter(run=solution.run).update(is_selected=False)
        solution.is_selected=True; solution.save(update_fields=['is_selected'])
        return Response({'id':str(solution.id),'runId':str(solution.run_id),'solutionIndex':solution.solution_index,'vesselId':str(solution.vessel_id),
            'vesselName':solution.vessel.name,'fuelConsumptionKg':float(solution.fuel_consumption_kg),'co2EmissionsKg':float(solution.co2_emissions_kg),
            'voyageCost':float(solution.voyage_cost),'currency':solution.currency,'durationHours':float(solution.duration_hours),
            'feasible':solution.feasible,'constraintNotes':solution.constraint_notes,'isSelected':solution.is_selected})
urlpatterns=[path('fleet-scenario/',FleetScenarioView.as_view()),path('runs/',RunView.as_view()),path('research-runs/',ResearchRunView.as_view()),path('pareto/',ParetoView.as_view()),path('pareto/<uuid:solution_id>/select/',ParetoView.as_view())]
