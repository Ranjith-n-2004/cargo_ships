import uuid
from django.db import models

class Cargo(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cargo_id = models.CharField(max_length=64, unique=True)
    cargo_type = models.CharField(max_length=128)
    weight_tonnes = models.DecimalField(max_digits=12, decimal_places=3)
    volume_m3 = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True)
    origin = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    required_delivery_date = models.DateField()
    special_handling = models.TextField(blank=True)
    max_allowable_draft_m = models.DecimalField(max_digits=8, decimal_places=3, null=True, blank=True)
    restrictions = models.TextField(blank=True)
    assigned_voyage = models.ForeignKey('voyages.Voyage', null=True, blank=True,
                                        on_delete=models.SET_NULL, related_name='cargo_items')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

# Create your models here.
