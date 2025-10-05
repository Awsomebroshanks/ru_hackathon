from rest_framework import serializers
from .models import DeliveryRequest, RobotStatus

class DeliveryRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryRequest
        fields = "__all__"
        read_only_fields = ("confirmation_id", "created_at", "last_update", "status")

class RobotStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = RobotStatus
        fields = "__all__"
        read_only_fields = ("timestamp",)
