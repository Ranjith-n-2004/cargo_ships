from decimal import Decimal
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from vessels.models import Vessel
from voyages.models import Voyage
from cargo.models import Cargo
from predictions.models import FuelPrediction
from accounting.models import FuelAccounting
from optimization.models import OptimizationRun

class DashboardView(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        active=Voyage.objects.exclude(status='Cancelled').exclude(status='Completed').count()
        fuel=sum((p.predicted_fuel_kg for p in FuelPrediction.objects.all()),Decimal('0'))
        co2=sum((a.co2_emissions_kg for a in FuelAccounting.objects.all()),Decimal('0'))
        cost=sum((a.fuel_expenditure for a in FuelAccounting.objects.all()),Decimal('0'))
        has_predictions=FuelPrediction.objects.exists()
        has_accounting=FuelAccounting.objects.exists()
        currency=FuelAccounting.objects.values_list('currency',flat=True).first() if has_accounting else None
        statuses={s:Vessel.objects.filter(operational_status=s).count() for s in ['Active','Idle','In Port','Maintenance','Dry Dock']}
        recent=Voyage.objects.all().order_by('-created_at')[:5]
        from voyages.serializers import VoyageSerializer
        run=OptimizationRun.objects.order_by('-created_at').first()
        opt_status=run.status if run else 'No runs'
        return Response({'totalVessels':Vessel.objects.count(),'activeVoyages':active,'registeredCargo':Cargo.objects.count(),
            'predictedFuelConsumptionKg':float(fuel),'hasFuelPredictions':has_predictions,
            'co2EmissionsKg':float(co2),'fuelExpenditure':float(cost),'hasAccountingRecords':has_accounting,'currency':currency,
            'optimizationStatus':opt_status,'recentVoyages':VoyageSerializer(recent,many=True).data,
            'vesselAvailability':[{'status':k,'count':v} for k,v in statuses.items()],'fuelAnalytics':[],
            'emissionAnalytics':[],'voyagePerformance':[]})
