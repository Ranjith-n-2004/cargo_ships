import uuid
from django.db import models

class ReportRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.CharField(max_length=32)
    title = models.CharField(max_length=200)
    generated_at = models.DateTimeField(auto_now_add=True)
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    columns = models.JSONField(default=list)
    rows = models.JSONField(default=list)

# Create your models here.
