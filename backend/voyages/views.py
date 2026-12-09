from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Voyage
from .serializers import VoyageSerializer
class VoyageViewSet(viewsets.ModelViewSet):
    queryset = Voyage.objects.all().prefetch_related('segments','cargo_items').select_related('vessel')
    serializer_class = VoyageSerializer
    permission_classes = (IsAuthenticated,)
    lookup_field = 'id'
