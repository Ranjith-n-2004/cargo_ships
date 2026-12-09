from django.db import models
from django.contrib.auth.models import User

class AccountProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='account_profile')
    organization = models.CharField(max_length=200, blank=True)
    department = models.CharField(max_length=200, blank=True)

# Create your models here.
