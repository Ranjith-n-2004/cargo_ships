from django.urls import path
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import OptimizationRun, OptimizationSolution
from voyages.models import Voyage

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
        voyage_id=request.data.get('voyageId')
        try: voyage=Voyage.objects.get(id=voyage_id)
        except Voyage.DoesNotExist: return Response({'detail':'Voyage not found.'},status=404)
        selected_ids=request.data.get('selectedVesselIds',[])
        from vessels.models import Vessel
        if selected_ids:
            valid_count=Vessel.objects.filter(id__in=selected_ids).count()
            if valid_count != len(set(selected_ids)):
                return Response({'detail':'One or more selected vessels do not exist.'},status=400)
        run=OptimizationRun.objects.create(voyage=voyage,algorithm=request.data.get('algorithm','MO-QPSO'),status='Failed',
            progress_percent=0,input_configuration=request.data.get('config',{}),summary_message='No feasible real-world optimization inputs are available. This run was not simulated.')
        run.completed_at=timezone.now();run.save()
        return Response({'id':str(run.id),'voyageId':str(voyage.id),'algorithm':run.algorithm,'status':run.status,
            'progressPercent':0,'createdAt':run.created_at.isoformat(),'completedAt':run.completed_at.isoformat(),'bestFuelKg':None,
            'bestCo2Kg':None,'bestCost':None,'bestDurationHours':None,'currency':run.currency,'assignedVesselName':None,'summaryMessage':run.summary_message},status=201)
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
urlpatterns=[path('runs/',RunView.as_view()),path('pareto/',ParetoView.as_view()),path('pareto/<uuid:solution_id>/select/',ParetoView.as_view())]
