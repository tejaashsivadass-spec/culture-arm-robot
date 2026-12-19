import logging
import time

import cv2
import numpy as np

logger = logging.getLogger(__name__)

MIN_CONTOUR_AREA = 500


def capture_image(camera_index=0):
    logger.info("Opening camera %d ...", camera_index)
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera {camera_index}")

    time.sleep(1.5)
    logger.info("Camera ready. Press SPACE to capture, ESC to cancel.")

    captured = None
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)
            display = frame.copy()
            cv2.putText(display, "SPACE = Capture", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display, "ESC = Cancel", (20, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.imshow("Culture Arm Camera", display)

            key = cv2.waitKey(1) & 0xFF
            if key == 32:
                captured = frame.copy()
                logger.info("Image captured.")
                break
            if key == 27:
                raise SystemExit("Capture cancelled by user.")
    finally:
        cap.release()
        cv2.destroyAllWindows()

    return captured


def detect_contour(frame):
    logger.info("Detecting contour ...")

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    valid = [c for c in contours if cv2.contourArea(c) > MIN_CONTOUR_AREA]
    if not valid:
        raise RuntimeError("No contour detected.")

    largest = max(valid, key=cv2.contourArea)
    contour = largest.reshape(-1, 2).astype(np.float32)

    logger.info("Contour detected with %d points.", len(contour))
    return contour
