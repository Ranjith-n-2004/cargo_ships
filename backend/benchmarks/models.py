import uuid
from django.db import models

class BenchmarkResult(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    algorithm = models.CharField(max_length=32)
    problem_scale = models.CharField(max_length=128)
    hypervolume = models.FloatField(default=0)
    convergence_rate = models.FloatField(default=0)
    runtime_seconds = models.FloatField(default=0)
    generations = models.PositiveIntegerField(default=0)
    pareto_front_size = models.PositiveIntegerField(default=0)
    generational_progress = models.JSONField(default=list)
    summary = models.TextField(blank=True)
    provenance = models.JSONField(default=dict)

# Create your models here.
