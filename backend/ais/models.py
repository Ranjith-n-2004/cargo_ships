import uuid
from django.db import models

class AISRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    mmsi = models.CharField(max_length=32)
    imo = models.CharField(max_length=32)
    vessel_name = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    speed_over_ground_knots = models.DecimalField(max_digits=8, decimal_places=3)
    course_over_ground_deg = models.DecimalField(max_digits=7, decimal_places=3)
    heading_deg = models.DecimalField(max_digits=7, decimal_places=3, null=True, blank=True)
    navigation_status = models.CharField(max_length=128)
    timestamp = models.DateTimeField()
    data_source = models.CharField(max_length=300)

# Create your models here.
