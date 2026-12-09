from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .ml_services.readiness import get_fuel_prediction_readiness


class FuelPredictionReadinessView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        return Response(get_fuel_prediction_readiness())
