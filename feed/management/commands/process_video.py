import time
import cv2
import base64
from django.core.management.base import BaseCommand
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from ultralytics import YOLO

# Import modules from the project root
import config
from video_stream import VideoStream
from event_handler import EventHandler

class Command(BaseCommand):
    help = 'Starts the video processing and streaming background task.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting video processing...'))

        try:
            vs = VideoStream(src=config.VIDEO_SOURCE).start()
            yolo = YOLO(config.MODEL_PATH, task='detect')
            event_handler = EventHandler()
            channel_layer = get_channel_layer()

            self.stdout.write(self.style.SUCCESS('Video stream and model loaded. Streaming to dashboard...'))

            while True:
                frame = vs.read()
                if frame is None:
                    time.sleep(0.1)
                    continue

                # Run YOLO prediction
                results = yolo.predict(frame, conf=0.5, verbose=False)
                annotated_frame = results[0].plot()

                # Check for detections and handle events
                for box in results[0].boxes:
                    class_id = int(box.cls[0])
                    class_name = yolo.names[class_id]
                    if class_name in config.WEAPON_CLASSES:
                        event_handler.handle_detection(frame, class_name)

                # Update recording if active
                event_handler.update_recording(annotated_frame)

                # Encode frame to JPEG and then to Base64
                _, buffer = cv2.imencode('.jpg', annotated_frame)
                frame_b64 = base64.b64encode(buffer).decode('utf-8')

                # Send frame to the WebSocket group
                async_to_sync(channel_layer.group_send)(
                    'video_feed_group',
                    {
                        'type': 'video.frame',  # Corresponds to the method name in the consumer
                        'frame': frame_b64
                    }
                )

        except IOError as e:
            self.stderr.write(self.style.ERROR(f"Error opening video stream: {e}"))
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('Video processing stopped by user.'))
        finally:
            if 'vs' in locals():
                vs.stop()