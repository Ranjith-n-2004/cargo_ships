import uuid
from django.db import models

class OptimizationRun(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voyage = models.ForeignKey('voyages.Voyage', on_delete=models.PROTECT)
    algorithm = models.CharField(max_length=32)
    status = models.CharField(max_length=16, default='Pending')
    progress_percent = models.PositiveSmallIntegerField(default=0)
    input_configuration = models.JSONField(default=dict)
    best_fuel_kg = models.DecimalField(max_digits=16, decimal_places=3, null=True)
    best_co2_kg = models.DecimalField(max_digits=16, decimal_places=3, null=True)
    best_cost = models.DecimalField(max_digits=16, decimal_places=3, null=True)
    best_duration_hours = models.DecimalField(max_digits=12, decimal_places=3, null=True)
    currency = models.CharField(max_length=8, default='USD')
    assigned_vessel_name = models.CharField(max_length=200, null=True, blank=True)
    summary_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

class OptimizationSolution(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    run = models.ForeignKey(OptimizationRun, on_delete=models.CASCADE, related_name='solutions')
    solution_index = models.PositiveIntegerField()
    vessel = models.ForeignKey('vessels.Vessel', on_delete=models.PROTECT)
    fuel_consumption_kg = models.DecimalField(max_digits=16, decimal_places=3)
    co2_emissions_kg = models.DecimalField(max_digits=16, decimal_places=3)
    voyage_cost = models.DecimalField(max_digits=16, decimal_places=3)
    currency = models.CharField(max_length=8, default='USD')
    duration_hours = models.DecimalField(max_digits=12, decimal_places=3)
    feasible = models.BooleanField(default=True)
    constraint_notes = models.TextField(blank=True)
    is_selected = models.BooleanField(default=False)


class SimulatedResearchRun(models.Model):
    """Persisted Phase 9 demo output, intentionally separate from live runs."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    algorithm = models.CharField(max_length=32)
    data_classification = models.CharField(max_length=16, default='SIMULATED', editable=False)
    status = models.CharField(max_length=16, default='Completed')
    input_configuration = models.JSONField(default=dict)
    objective_names = models.JSONField(default=list)
    pareto_solutions = models.JSONField(default=list)
    provenance = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

# Create your models here.
