from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import DeliveryRequest, RobotStatus
from .serializers import DeliveryRequestSerializer, RobotStatusSerializer
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

@api_view(["POST"])
def create_request(request):
    serializer = DeliveryRequestSerializer(data=request.data)
    if serializer.is_valid():
        dr = serializer.save()
        # respond with confirmation id and initial status
        return Response({
            "confirmation_id": dr.confirmation_id,
            "status": dr.status
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["GET"])
def get_status(request, confirmation_id):
    try:
        dr = DeliveryRequest.objects.get(confirmation_id=confirmation_id)
    except DeliveryRequest.DoesNotExist:
        return Response({"detail":"Not found"}, status=status.HTTP_404_NOT_FOUND)
    latest = dr.updates.order_by("-timestamp").first()
    data = {
        "confirmation_id": dr.confirmation_id,
        "status": dr.status,
        "dropoff": dr.dropoff,
        "last_update": dr.last_update,
        "robot_location": [latest.latitude, latest.longitude] if latest else None,
        "eta": latest.eta if latest else None
    }
    return Response(data)

@api_view(["POST"])
def robot_update(request):
    """
    Robot (Pi) posts updates like:
    {
      "confirmation_id": "RUABC123",
      "latitude": 40.5,
      "longitude": -74.4,
      "battery": 82.3,
      "eta": "2 min",
      "status": "en_route",
      "raw": {...}
    }
    """
    payload = request.data
    cid = payload.get("confirmation_id")
    if not cid:
        return Response({"error": "confirmation_id required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        dr = DeliveryRequest.objects.get(confirmation_id=cid)
    except DeliveryRequest.DoesNotExist:
        return Response({"error":"invalid confirmation_id"}, status=status.HTTP_400_BAD_REQUEST)

    # Update delivery status if provided
    if "status" in payload:
        dr.status = payload["status"]
        dr.save()

    rs_data = {
        "delivery": dr.id,
        "latitude": payload.get("latitude"),
        "longitude": payload.get("longitude"),
        "battery": payload.get("battery"),
        "eta": payload.get("eta"),
        "raw": payload.get("raw", {})
    }
    rs_serializer = RobotStatusSerializer(data=rs_data)
    if rs_serializer.is_valid():
        rs = rs_serializer.save()
    else:
        return Response(rs_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Broadcast update via channels
    channel_layer = get_channel_layer()
    group_name = f"delivery_{dr.confirmation_id}"
    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            "type": "delivery.update",
            "event": "robot_update",
            "data": {
                "confirmation_id": dr.confirmation_id,
                "status": dr.status,
                "latitude": rs.latitude,
                "longitude": rs.longitude,
                "eta": rs.eta,
                "battery": rs.battery,
                "timestamp": rs.timestamp.isoformat()
            }
        }
    )

    return Response({"ok": True})
