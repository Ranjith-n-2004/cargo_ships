from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
class RouteUnavailable(APIView):
    authentication_classes=()
    permission_classes=(AllowAny,)
    def post(self,request):
        return Response({'detail':'Route planning data source is unavailable. No route was generated.'},status=503)
urlpatterns=[path('plan/',RouteUnavailable.as_view())]
