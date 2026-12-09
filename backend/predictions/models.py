import uuid
from django.db import models

class FuelPrediction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vessel = models.ForeignKey('vessels.Vessel', on_delete=models.PROTECT)
    voyage = models.ForeignKey('voyages.Voyage', null=True, blank=True, on_delete=models.SET_NULL)
    route_segment = models.ForeignKey('voyages.VoyageSegment', null=True, blank=True, on_delete=models.SET_NULL)
    scope = models.CharField(max_length=16)
    model_used = models.CharField(max_length=128)
    baseline_model = models.CharField(max_length=128, blank=True)
    qpso_tuned = models.BooleanField(default=False)
    predicted_fuel_kg = models.DecimalField(max_digits=16, decimal_places=3)
    predicted_rate_kg_per_hour = models.DecimalField(max_digits=16, decimal_places=3)
    baseline_fuel_kg = models.DecimalField(max_digits=16, decimal_places=3, null=True, blank=True)
    estimated_duration_hours = models.DecimalField(max_digits=12, decimal_places=3)
    input_payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
