import uuid
from django.db import models

class FuelAccounting(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voyage = models.ForeignKey('voyages.Voyage', on_delete=models.PROTECT)
    prediction = models.ForeignKey('predictions.FuelPrediction', on_delete=models.PROTECT)
    fuel_type = models.CharField(max_length=32)
    predicted_fuel_kg = models.DecimalField(max_digits=16, decimal_places=3)
    fuel_price_per_kg = models.DecimalField(max_digits=16, decimal_places=6)
    fuel_expenditure = models.DecimalField(max_digits=16, decimal_places=3)
    currency = models.CharField(max_length=8, default='USD')
    emission_factor = models.DecimalField(max_digits=16, decimal_places=6)
    co2_emissions_kg = models.DecimalField(max_digits=16, decimal_places=3)
    provenance = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
