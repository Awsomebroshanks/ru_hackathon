from django.db import models
import uuid
from django.utils import timezone

def gen_confirmation():
    return "RU" + uuid.uuid4().hex[:6].upper()

class DeliveryRequest(models.Model):
    confirmation_id = models.CharField(max_length=16, default=gen_confirmation, unique=True)
    user_name = models.CharField(max_length=100, blank=True)
    pickup = models.CharField(max_length=200, default="RU Food Pantry")
    dropoff = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=50, default="queued")  # queued, en_route, arrived, delivered, canceled
    last_update = models.DateTimeField(auto_now=True)

class RobotStatus(models.Model):
    delivery = models.ForeignKey(DeliveryRequest, on_delete=models.CASCADE, related_name="updates")
    latitude = models.FloatField(null=True)
    longitude = models.FloatField(null=True)
    eta = models.CharField(max_length=64, blank=True, null=True)
    battery = models.FloatField(null=True)
    raw = models.JSONField(default=dict)  # store raw sensor payload
    timestamp = models.DateTimeField(default=timezone.now)
