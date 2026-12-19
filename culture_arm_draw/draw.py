"""
Culture Arm draw pipeline, inverse-kinematics version.

    python draw_ik.py

Capture -> detect contour -> (classify, for the log only) -> plan the real
outline with inverse kinematics -> plot + print -> ask for confirmation ->
send MOVEJ commands to the robot.

Unlike draw.py, this draws the ACTUAL contour you captured, not a stored
shape.  The robot will not move until kinematics.IK_CALIBRATED is True.
"""

import logging
import sys

from culture_arm_draw import classify, kinematics, serial_comm, visualize, vision

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)-7s %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("draw_ik")

# Number of decimals in MOVEJ angles.  0 sends whole degrees.  Set to 1 only
# if the firmware's MOVEJ parser accepts decimals.
MOVEJ_DECIMALS = 0


def main():
    logger.info("=== Culture Arm Draw Pipeline (inverse kinematics) ===")

    logger.info("Stage 1/6: Capturing image ...")
    frame = vision.capture_image()

    logger.info("Stage 2/6: Detecting contour ...")
    contour = vision.detect_contour(frame)

    logger.info("Stage 3/6: Classifying shape (for the log only) ...")
    shape_name = classify.classify_shape(contour) or "UNKNOWN"
    logger.info("Detected shape: %s", shape_name)

    logger.info("Stage 4/6: Planning the path with inverse kinematics ...")
    try:
        paper_path, joints = kinematics.plan_drawing(contour)
    except kinematics.PathError as exc:
        logger.error("Cannot draw this shape: %s", exc)
        sys.exit(1)

    logger.info("Stage 5/6: Displaying plot ...")
    visualize.show_pipeline(contour, joints, shape_name)

    logger.info("Stage 6/6: Joint angles (base, shoulder, elbow, wrist):")
    for i, (b, s, e, w) in enumerate(joints):
        print(f"  {i}: base={b:.1f} shoulder={s:.1f} elbow={e:.1f} wrist={w:.1f}")

    if not kinematics.IK_CALIBRATED:
        logger.warning(
            "DRY RUN ONLY: kinematics.IK_CALIBRATED is False, so the robot will "
            "not move. Check the geometry and servo mapping in kinematics.py "
            "first, then set IK_CALIBRATED = True.")
        return

    answer = input("\nExecute drawing? (Y/N): ").strip().upper()
    if answer != "Y":
        logger.info("Execution cancelled by user.")
        return

    commands = kinematics.joint_path_to_commands(joints, MOVEJ_DECIMALS)
    logger.info("Connecting to Arduino ...")
    ser = serial_comm.connect()
    try:
        logger.info("Sending %d commands ...", len(commands))
        if serial_comm.send_commands(ser, commands):
            logger.info("Drawing complete.")
        else:
            logger.error("Drawing did not complete successfully.")
    finally:
        ser.close()
        logger.info("Serial connection closed.")


if __name__ == "__main__":
    main()
