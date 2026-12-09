import uuid
from django.db import models

class Vessel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vessel_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    vessel_type = models.CharField(max_length=32)
    deadweight_tonnage = models.DecimalField(max_digits=12, decimal_places=3)
    cargo_capacity = models.DecimalField(max_digits=12, decimal_places=3)
    cargo_capacity_unit = models.CharField(max_length=8, default='t')
    max_draft = models.DecimalField(max_digits=8, decimal_places=3)
    length = models.DecimalField(max_digits=8, decimal_places=3)
    breadth = models.DecimalField(max_digits=8, decimal_places=3)
    service_speed = models.DecimalField(max_digits=8, decimal_places=3)
    fuel_type = models.CharField(max_length=32)
    sfoc = models.DecimalField(max_digits=10, decimal_places=4)
    base_fuel_rate_kg_per_hour = models.DecimalField(max_digits=12, decimal_places=3)
    aux_fuel_rate_kg_per_hour = models.DecimalField(max_digits=12, decimal_places=3)
    operational_status = models.CharField(max_length=32, default='Active')
    max_wind_speed_tolerance_knots = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    max_wave_height_tolerance_m = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

# Create your models here.
