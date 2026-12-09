from django.urls import path
from decimal import Decimal
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import FuelAccounting
class AccountingSummary(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        qs=FuelAccounting.objects.all()
        total=sum((x.predicted_fuel_kg for x in qs),Decimal('0'))
        cost=sum((x.fuel_expenditure for x in qs),Decimal('0'))
        co2=sum((x.co2_emissions_kg for x in qs),Decimal('0'))
        currency=qs.values_list('currency',flat=True).first() if qs.exists() else None
        count=len(set(qs.values_list('voyage_id',flat=True)))
        avg=sum((x.fuel_price_per_kg for x in qs),Decimal('0'))/len(qs) if qs else Decimal('0')
        return Response({'hasRecords':qs.exists(),'totalFuelKg':float(total),'averageFuelPricePerTonne':float(avg)*1000,'totalFuelExpenditure':float(cost),'currency':currency,'totalCo2EmissionsKg':float(co2),'voyageCount':count})
class VoyageAccounting(APIView):
    permission_classes=(IsAuthenticated,)
    def get(self,request):
        records=[]
        for voyage in __import__('voyages.models',fromlist=['Voyage']).Voyage.objects.all().prefetch_related('cargo_items'):
            accounting=FuelAccounting.objects.filter(voyage=voyage).select_related('prediction').first()
            vessel=voyage.vessel
            if accounting:
                records.append({'id':str(accounting.id),'voyageId':str(voyage.id),'vesselName':vessel.name if vessel else '',
                    'fuelType':accounting.fuel_type,'predictedFuelKg':float(accounting.predicted_fuel_kg),
                    'fuelPricePerKg':float(accounting.fuel_price_per_kg),'fuelExpenditure':float(accounting.fuel_expenditure),
                    'currency':accounting.currency,'emissionFactorKgCo2PerKgFuel':float(accounting.emission_factor),
                    'co2EmissionsKg':float(accounting.co2_emissions_kg),'segments':[]})
        return Response(records)
urlpatterns=[path('summary/',AccountingSummary.as_view()),path('voyages/',VoyageAccounting.as_view())]
