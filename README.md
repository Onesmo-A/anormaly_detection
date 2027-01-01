<<<<<<< HEAD
# MACHINE LEARNING-POWERED ANOMALY DETECTION FOR ARMED ASSAULTS

Final-year Computer Science degree project at **St. Joseph College of Engineering and Technology**.

## Overview

This project explores the use of computer vision and machine learning to support security monitoring. It processes live video frames with a trained YOLO object-detection model and looks for the weapon classes configured by the project (currently `guns` and `knife`).

When a configured class is detected, the application can sound an alarm, save a snapshot, record a short video clip, and add an entry to a CSV event log. A Django dashboard can also display annotated frames over a WebSocket connection.

## Features

- Detect configured weapon objects in webcam or network-camera video.
- Display detections and annotated frames.
- Trigger an alarm with a configurable cooldown.
- Save snapshots, short video recordings, and CSV event records.
- Stream processed frames to a Django dashboard using Django Channels.

## Important scope and safety note

The current implementation detects objects in video frames; it does **not** determine whether an armed assault is taking place, identify intent, or understand a person's actions. Detection may produce false positives or miss objects. Treat alerts as prompts for human review, not as proof of a crime or a substitute for emergency services.

## How it works

1. `VideoStream` reads frames from the configured video source.
2. The YOLO model analyzes frames and identifies objects.
3. `EventHandler` handles alarms, snapshots, recordings, and CSV logging.
4. The standalone application displays the processed video locally, or the Django video-processing command broadcasts frames to the dashboard.

## Technology

- Python, Ultralytics YOLO, ONNX Runtime, and OpenCV
- Django, Django Channels, Daphne, and Redis for the dashboard/WebSocket path

## Requirements

- Python with the packages listed in [`requirements.txt`](requirements.txt)
- A webcam or a network video stream accessible to the computer running inference
- The model file configured in [`config.py`](config.py) (defaults to `best.onnx`)
- Redis listening at `127.0.0.1:6379` when using the Django dashboard

## Setup on Windows

Run these commands from the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Make sure the configured model file exists and that the video source is available. By default, `VIDEO_SOURCE = 0` selects the first locally connected webcam. For a network camera, configure its RTSP URL locally; do not commit camera usernames, passwords, or other credentials.

## Run the standalone detector

```powershell
python main.py
```

This opens the local video window. Press **q** to close it.

## Run the Django dashboard

Start a Redis server and leave it running. Then, in one terminal, run the ASGI server:

```powershell
python manage.py migrate
daphne -b 127.0.0.1 -p 8000 security_dashboard.asgi:application
```

In a second terminal, from the project directory and with the Python environment activated, start video processing:

```powershell
python manage.py process_video
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in a browser. The video-processing command must be able to access the camera or network stream.

## Configuration

Update [`config.py`](config.py) to change the video source, model path, detection classes, alarm cooldown, recording duration, or output folders. Keep credentials out of source files and Git history.

## Deployment considerations

The project is designed around a video source accessible to the machine performing inference. A cloud server cannot use your computer's webcam simply by setting `VIDEO_SOURCE = 0`; the camera feed must be securely made available to the server, or inference must run on a computer that can access the camera.

Before exposing the dashboard to the internet, configure production secrets and allowed hosts, use a remotely reachable Redis service, serve WebSockets securely over `wss://`, and plan persistent storage for event data and recordings. The current development settings are not production-ready.
=======
# anormaly_detection
>>>>>>> origin/main
