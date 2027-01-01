import os
import time
import cv2
import csv
import threading
from playsound import playsound
import config


class EventHandler:
    """
    Handles all events that occur upon weapon detection, such as
    playing alarms, recording video, taking snapshots, and logging.
    """

    def __init__(self):
        self.last_alarm_time = 0
        self.is_recording = False
        self.recording_start_time = 0
        self.video_writer = None
        self.video_filename = ""
        self.snapshot_filename = ""

        # Ensure output directories exist
        os.makedirs(config.OUTPUT_DIR_RECORDINGS, exist_ok=True)
        os.makedirs(config.OUTPUT_DIR_SNAPSHOTS, exist_ok=True)

    def handle_detection(self, frame, class_name):
        """Main function to trigger all event actions."""
        current_time = time.time()

        # Start recording and logging if it's a new event
        if not self.is_recording:
            self.is_recording = True
            self.recording_start_time = current_time
            timestamp = time.strftime("%Y%m%d-%H%M%S")

            self.video_filename = os.path.join(
                config.OUTPUT_DIR_RECORDINGS, f"alert_{timestamp}.mp4"
            )
            self.snapshot_filename = os.path.join(
                config.OUTPUT_DIR_SNAPSHOTS, f"alert_{timestamp}.jpg"
            )

            # Save snapshot and start video writer
            cv2.imwrite(self.snapshot_filename, frame)
            h, w, _ = frame.shape
            self.video_writer = cv2.VideoWriter(
                self.video_filename, cv2.VideoWriter_fourcc(*"mp4v"), 10, (w, h)
            )

            self._log_event("Weapon Detected", f"Weapon: {class_name}")
            print(f"[INFO] Event logged and recording started: {self.video_filename}")

        # Trigger audible alarm based on cooldown
        if current_time - self.last_alarm_time > config.ALARM_COOLDOWN_SECONDS:
            sound_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), config.ALARM_SOUND_PATH
            )
            threading.Thread(target=playsound, args=(sound_path,), daemon=True).start()
            self.last_alarm_time = current_time

    def update_recording(self, annotated_frame):
        """Continues or stops the recording based on duration."""
        if self.is_recording:
            self.video_writer.write(annotated_frame)
            if (
                time.time() - self.recording_start_time
                > config.RECORDING_DURATION_SECONDS
            ):
                self.is_recording = False
                self.video_writer.release()
                print(f"[INFO] Finished recording: {self.video_filename}")

    def _log_event(self, event_type, details):
        timestamp_log = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(config.LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            if not os.path.exists(
                config.LOG_FILE
            ):  # Check if file exists instead of size
                writer.writerow(
                    ["Timestamp", "EventType", "Details", "VideoFile", "SnapshotFile"]
                )
            writer.writerow(
                [
                    timestamp_log,
                    event_type,
                    details,
                    os.path.basename(self.video_filename),
                    os.path.basename(self.snapshot_filename),
                ]
            )
