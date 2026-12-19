"""
Culture Arm draw pipeline entry point.

    python draw.py

Capture -> detect contour -> classify shape -> look up the shape's
predefined (calibrated) robot coordinates -> plot + print them -> ask for
confirmation -> execute on the real robot only if confirmed.

No inverse kinematics and no new coordinates are introduced here: the
robot is driven by sending the classified shape's name as a single serial
command (e.g. "TRIANGLE"), which the firmware already knows how to draw
from its own calibrated, unmodified coordinates.
"""

import logging
import sys

from culture_arm_draw import classify, coordinates, serial_comm, visualize, vision

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)-7s %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("draw")


def main():
    logger.info("=== Culture Arm Draw Pipeline ===")

    logger.info("Stage 1/6: Capturing image ...")
    frame = vision.capture_image()

    logger.info("Stage 2/6: Detecting contour ...")
    contour = vision.detect_contour(frame)

    logger.info("Stage 3/6: Classifying shape ...")
    shape_name = classify.classify_shape(contour)
    if shape_name is None:
        logger.error("Could not classify the detected contour into a known shape. Aborting.")
        sys.exit(1)
    logger.info("Detected shape: %s", shape_name)

    logger.info("Stage 4/6: Loading predefined robot coordinates for %s ...", shape_name)
    robot_coords = coordinates.get_predefined_coordinates(shape_name)

    logger.info("Stage 5/6: Displaying plot ...")
    visualize.show_pipeline(contour, robot_coords, shape_name)

    logger.info("Stage 6/6: Robot coordinates (base, shoulder, elbow, wrist):")
    for i, (base, shoulder, elbow, wrist) in enumerate(robot_coords):
        print(f"  {i}: base={base:.1f} shoulder={shoulder:.1f} elbow={elbow:.1f} wrist={wrist:.1f}")

    answer = input("\nExecute drawing? (Y/N): ").strip().upper()
    if answer != "Y":
        logger.info("Execution cancelled by user.")
        return

    logger.info("Connecting to Arduino ...")
    ser = serial_comm.connect()
    try:
        logger.info("Executing %s on the robot ...", shape_name)
        success = serial_comm.send_shape_command(ser, shape_name)
        if success:
            logger.info("Drawing complete.")
        else:
            logger.error("Drawing did not complete successfully.")
    finally:
        ser.close()
        logger.info("Serial connection closed.")


if __name__ == "__main__":
    main()
