import uuid
from django.db import models
from vessels.models import Vessel

class Voyage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voyage_id = models.CharField(max_length=64, unique=True)
    vessel = models.ForeignKey(Vessel, null=True, blank=True, on_delete=models.PROTECT, related_name='voyages')
    origin_port = models.CharField(max_length=200)
    destination_port = models.CharField(max_length=200)
    departure_time = models.DateTimeField()
    required_delivery_date = models.DateTimeField()
    status = models.CharField(max_length=32, default='Planned')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class VoyageSegment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voyage = models.ForeignKey(Voyage, on_delete=models.CASCADE, related_name='segments')
    segment_order = models.PositiveIntegerField()
    origin_waypoint = models.CharField(max_length=200)
    destination_waypoint = models.CharField(max_length=200)
    distance_nm = models.DecimalField(max_digits=12, decimal_places=3)
    planned_speed_knots = models.DecimalField(max_digits=8, decimal_places=3)

    class Meta:
        unique_together = ('voyage', 'segment_order')

# Create your models here.
