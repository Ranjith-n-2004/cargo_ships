from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import WeatherRecord
from .serializers import WeatherSerializer
class WeatherViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class=WeatherSerializer
    permission_classes=(IsAuthenticated,)
    def get_queryset(self):
        qs=WeatherRecord.objects.all().order_by('-recorded_at')
        region=self.request.query_params.get('region')
        if region: qs=qs.filter(region_or_port__icontains=region)
        return qs
