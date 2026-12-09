from django.urls import path
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import FuelPrediction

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
        return Response({'detail':'Fuel prediction unavailable: the trained XGBoost model requires 28 contemporaneous features, but the frontend/API payload does not provide a validated complete 28-feature operational mapping.'},status=503)
urlpatterns=[path('fuel/',FuelPredictionView.as_view())]
