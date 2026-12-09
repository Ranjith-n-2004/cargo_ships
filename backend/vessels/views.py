from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Vessel
from .serializers import VesselSerializer

class VesselViewSet(viewsets.ModelViewSet):
    queryset = Vessel.objects.all().order_by('name')
    serializer_class = VesselSerializer
    permission_classes = (IsAuthenticated,)
    lookup_field = 'id'
    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.query_params.get('search')
        status = self.request.query_params.get('operationalStatus')
        if search: qs = qs.filter(name__icontains=search)
        if status: qs = qs.filter(operational_status=status)
        return qs
