import json
from channels.generic.websocket import AsyncWebsocketConsumer

class VideoFeedConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = 'video_feed_group'
        # Jiunge na group
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Ondoka kwenye group
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    # Pokea ujumbe kutoka kwenye group
    async def video_frame(self, event):
        frame_data = event['frame']

        # Tuma fremu kwenda kwenye WebSocket
        await self.send(text_data=json.dumps({
            'frame': frame_data
        }))