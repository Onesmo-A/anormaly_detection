from django.urls import re_path
from feed.consumers import VideoFeedConsumer

websocket_urlpatterns = [
    re_path(r'ws/video_feed/$', VideoFeedConsumer.as_asgi()),
]