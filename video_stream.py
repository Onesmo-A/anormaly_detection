import cv2
import threading
import time
import queue  # Import the 'queue' module
from queue import Empty


class VideoStream:
    """
    A class to read frames from a video source in a separate thread.
    This prevents the main processing loop from blocking and lagging due to I/O waits.
    It also handles automatic reconnection for network streams.
    """

    def __init__(self, src=0):
        self.source = src
        self.stopped = False
        self.q = queue.Queue(maxsize=1)

        # Open the stream and handle potential errors at initialization
        if isinstance(self.source, int):
            self.stream = cv2.VideoCapture(self.source)
        else:
            # Use FFMPEG backend for network streams
            self.stream = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)

        if not self.stream.isOpened():
            # If the stream can't be opened, stop execution.
            raise IOError(f"Cannot open video source: {self.source}")

    def start(self):
        """Starts the thread to read frames from the video stream."""
        thread = threading.Thread(target=self.update, args=())
        thread.daemon = True
        thread.start()
        return self

    def update(self):
        """The main loop for the thread that reads frames."""
        while not self.stopped:
            if not self.stream.isOpened():
                self.reconnect_stream()
                continue

            (grabbed, frame) = self.stream.read()

            if not grabbed:
                # If the stream is disconnected, attempt to reconnect
                self.reconnect_stream()
                continue

            # If the queue is full, discard the old frame and put the new one
            if self.q.full():
                try:
                    self.q.get_nowait()
                except Empty:
                    pass

            self.q.put(frame)

    def reconnect_stream(self):
        """Closes and reopens the video stream after a delay."""
        print("[WARNING] Stream disconnected. Attempting to reconnect in 5 seconds...")
        if self.stream:
            self.stream.release()

        time.sleep(5.0)  # Wait before retrying

        # Re-initialize the VideoCapture object
        if isinstance(self.source, int):
            self.stream = cv2.VideoCapture(self.source)
        else:
            self.stream = cv2.VideoCapture(self.source, cv2.CAP_FFMPEG)

        if not self.stream.isOpened():
            print(f"[ERROR] Failed to reopen stream. Source: {self.source}")

    def read(self):
        """Retrieves a frame from the queue, with a timeout."""
        try:
            return self.q.get(timeout=1)
        except Empty:
            # This can happen if the stream is slow or disconnected
            return None

    def stop(self):
        """Stops the thread and releases video source."""
        self.stopped = True
        # Wait for the thread to finish
        time.sleep(0.1)
        if self.stream:
            self.stream.release()
