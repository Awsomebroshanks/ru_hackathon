import json
from channels.generic.websocket import AsyncWebsocketConsumer

class DeliveryConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Expect the frontend to open ws to: /ws/delivery/<confirmation_id>/
        self.confirmation_id = self.scope["url_route"]["kwargs"]["confirmation_id"]
        self.group_name = f"delivery_{self.confirmation_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        # optionally send current state on connect
        await self.send(json.dumps({"event":"connected","confirmation_id": self.confirmation_id}))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        # Client->server messages (not strictly needed for this demo)
        try:
            data = json.loads(text_data)
        except:
            data = {}
        # echo or process commands if desired
        await self.send(json.dumps({"event":"echo","data":data}))

    # Handler called by group_send in views
    async def delivery_update(self, event):
        await self.send(json.dumps({
            "event": event.get("event"),
            "data": event.get("data")
        }))
