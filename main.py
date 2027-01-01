import cv2
from ultralytics import YOLO
import time

import config
from video_stream import VideoStream
from event_handler import EventHandler

if __name__ == "__main__":
    print("[INFO] Loading YOLOv8 model...")
    model = YOLO(config.MODEL_PATH, task="detect")
    print("[INFO] Model loaded successfully.")
    print(f"[INFO] Model classes: {model.names}")

    print("[INFO] Starting video stream...")
    vs = VideoStream(src=config.VIDEO_SOURCE).start()
    event_handler = EventHandler()
    time.sleep(2.0)  # Give the camera sensor some time to warm up
    print("[INFO] Video stream started. Press 'q' to quit.")

    start_time = time.time()
    frame_count = 0

    while True:
        frame = vs.read()
        if frame is None:
            continue

        small_frame = cv2.resize(frame, config.RESIZE_DIM)
        results = model(small_frame, verbose=False, device="cpu")

        weapon_detected = False
        for box in results[0].boxes:
            class_id = int(box.cls)
            class_name = model.names[class_id]
            if class_name.lower() in config.WEAPON_CLASSES:
                weapon_detected = True
                event_handler.handle_detection(frame, class_name)
                break

        annotated_frame = results[0].plot(img=frame)

        event_handler.update_recording(annotated_frame)

        if weapon_detected:
            h, w, _ = annotated_frame.shape
            cv2.rectangle(annotated_frame, (0, 0), (w, h), (0, 0, 255), 20)

        frame_count += 1
        elapsed_time = time.time() - start_time
        if elapsed_time > 1:
            fps = frame_count / elapsed_time
            start_time = time.time()
            frame_count = 0
            cv2.putText(
                annotated_frame,
                f"FPS: {fps:.2f}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )

        cv2.imshow("Security Feed", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    print("[INFO] Closing application...")
    cv2.destroyAllWindows()
    vs.stop()
