from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.views import APIView
from rest_framework.response import Response

class HealthView(APIView):
    authentication_classes = ()
    permission_classes = ()
    def get(self, request): return Response({'status':'ok'})

urlpatterns=[
 path('admin/',admin.site.urls),
 path('api/health/',HealthView.as_view()),
 path('api/auth/',include('accounts.urls')),
 path('api/vessels/',include('vessels.urls')),
 path('api/cargo/',include('cargo.urls')),
 path('api/voyages/',include('voyages.urls')),
 path('api/dashboard/',include('dashboard.urls')),
 path('api/routes/',include('routes.urls')),
 path('api/predictions/',include('predictions.urls')),
 path('api/accounting/',include('accounting.urls')),
 path('api/weather/',include('weather.urls')),
 path('api/ais/',include('ais.urls')),
 path('api/optimization/',include('optimization.urls')),
 path('api/benchmarks/',include('benchmarks.urls')),
 path('api/reports/',include('reports.urls')),
 path('api/schema/',SpectacularAPIView.as_view(),name='schema'),
 path('api/docs/',SpectacularSwaggerView.as_view(url_name='schema')),
]
