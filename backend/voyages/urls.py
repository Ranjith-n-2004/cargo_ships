from rest_framework.routers import DefaultRouter
from .views import VoyageViewSet
router = DefaultRouter()
router.register('', VoyageViewSet, basename='voyage')
urlpatterns = router.urls
