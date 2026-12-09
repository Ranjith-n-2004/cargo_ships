import uuid
from django.db import models

class WeatherRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    region_or_port = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    wind_speed_knots = models.DecimalField(max_digits=8, decimal_places=3)
    wave_height_m = models.DecimalField(max_digits=8, decimal_places=3)
    recorded_at = models.DateTimeField()
    route_impact_evaluation = models.TextField(blank=True)
    data_source = models.CharField(max_length=300)

# Create your models here.
