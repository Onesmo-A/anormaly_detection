"""
Configuration file for the security detection project.
All settings and constants are defined here.
"""

# --- Camera and Model Configuration ---
# Video source for RTSP stream
# VIDEO_SOURCE = "rtsp://<username>:<password>@<camera-host>:<port>/<stream-path>"
# Use 0 for webcam
VIDEO_SOURCE = 0  # Use 0 for webcam
MODEL_PATH = "best.onnx"
RESIZE_DIM = (320, 320)
WEAPON_CLASSES = ["guns", "knife"]

# --- Alarm and Event Configuration ---
ALARM_SOUND_PATH = "alarm.wav"
ALARM_COOLDOWN_SECONDS = 10

# --- Recording and Logging Configuration ---
RECORDING_DURATION_SECONDS = 10
OUTPUT_DIR_RECORDINGS = "recordings"
OUTPUT_DIR_SNAPSHOTS = "snapshots"
LOG_FILE = "security_events.csv"
