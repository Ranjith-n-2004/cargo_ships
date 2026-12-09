from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import AISRecord
from .serializers import AISSerializer
class AISViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class=AISSerializer
    permission_classes=(IsAuthenticated,)
    def get_queryset(self):
        qs=AISRecord.objects.all().order_by('-timestamp')
        mmsi=self.request.query_params.get('mmsi')
        imo=self.request.query_params.get('imo')
        if mmsi: qs=qs.filter(mmsi=mmsi)
        if imo: qs=qs.filter(imo=imo)
        return qs
