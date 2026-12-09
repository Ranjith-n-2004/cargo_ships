from rest_framework.routers import DefaultRouter
from .views import AISViewSet
router=DefaultRouter();router.register('records',AISViewSet,basename='ais');urlpatterns=router.urls
