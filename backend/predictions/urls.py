from django.urls import path
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import FuelPrediction
from .views import FuelPredictionReadinessView
from .manual import ManualFuelView, VoyageFuelView
from .evaluation import FuelEvaluationView

class FuelPredictionView(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        return Response([{'id':str(x.id),'createdAt':x.created_at.isoformat(),'vesselId':str(x.vessel_id),
            'vesselName':x.vessel.name,'voyageId':str(x.voyage_id) if x.voyage_id else None,
            'routeSegmentId':str(x.route_segment_id) if x.route_segment_id else None,'scope':x.scope,
            'modelUsed':x.model_used,'baselineModel':x.baseline_model,'qpsoTuned':x.qpso_tuned,
            'predictedFuelKg':float(x.predicted_fuel_kg),'predictedRateKgPerHour':float(x.predicted_rate_kg_per_hour),
            'baselineFuelKg':float(x.baseline_fuel_kg) if x.baseline_fuel_kg is not None else None,
            'estimatedDurationHours':float(x.estimated_duration_hours)} for x in FuelPrediction.objects.select_related('vessel').all()])
    def post(self,request):
        return Response({
            'code': 'ML_INTEGRATION_PARTIALLY_COMPLETED',
            'detail': (
                'Operational fuel prediction is unavailable. The verified QPSO XGBoost artifact '
                'requires 28 time-aligned features and an eligible shaft-power history; the current '
                'vessel, AIS, weather, and request data do not provide that validated mapping. '
                'The development artifact was trained on cruise and offshore support vessels, not '
                'cargo vessels. No MLP artifact matches this 28-feature deployment schema and '
                'cargo-vessel readiness gate.'
            ),
            'verifiedArtifacts': ['XGBoost QPSO FullData'],
            'availableModels': [],
            'unavailableModels': {
                'MLP': 'No deployment-compatible trained MLP model is available.'
            },
        }, status=503)
urlpatterns = [
    path('fuel/voyage/', VoyageFuelView.as_view()),
    path('fuel/manual/', ManualFuelView.as_view()),
    path('fuel/readiness/', FuelPredictionReadinessView.as_view()),
    path('fuel/evaluation/', FuelEvaluationView.as_view()),
    path('fuel/', FuelPredictionView.as_view()),
]
