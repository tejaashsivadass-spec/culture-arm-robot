import logging

import numpy as np
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)

# Servo travel envelope (calibrated center 90, +100 deg / -80 deg, clamped
# to the firmware's 0-180 hard limit). This is a joint-angle boundary, not
# a Cartesian workspace -- see the note in draw.py about why there is no
# Cartesian/mm boundary here.
JOINT_MIN = 10
JOINT_MAX = 180


def show_pipeline(contour, robot_coords, shape_name):
    logger.info("Rendering pipeline plot for %s ...", shape_name)

    contour = np.asarray(contour, dtype=float)
    coords = np.asarray(robot_coords, dtype=float)

    fig, (ax_contour, ax_robot) = plt.subplots(1, 2, figsize=(12, 6))

    ax_contour.plot(contour[:, 0], contour[:, 1], '-', linewidth=1, color="tab:blue")
    step = max(1, len(contour) // 20)
    for i in range(0, len(contour), step):
        ax_contour.annotate(str(i), (contour[i, 0], contour[i, 1]), fontsize=6)
    ax_contour.invert_yaxis()
    ax_contour.set_title(f"Detected Contour ({shape_name})")
    ax_contour.set_xlabel("pixel x")
    ax_contour.set_ylabel("pixel y")
    ax_contour.set_aspect("equal")
    ax_contour.grid(True)

    base = coords[:, 0]
    elbow = coords[:, 2]

    ax_robot.plot(
        [JOINT_MIN, JOINT_MAX, JOINT_MAX, JOINT_MIN, JOINT_MIN],
        [JOINT_MIN, JOINT_MIN, JOINT_MAX, JOINT_MAX, JOINT_MIN],
        linewidth=2, color="red", label="Servo travel limit",
    )
    ax_robot.plot(base, elbow, '-o', markersize=5, linewidth=2,
                  color="tab:blue", label="Robot path")
    for i, (b, e) in enumerate(zip(base, elbow)):
        ax_robot.annotate(str(i), (b, e), textcoords="offset points",
                           xytext=(5, 5), fontsize=8)

    ax_robot.scatter(base[0], elbow[0], s=100, marker='o',
                      color='green', zorder=5, label='start')
    ax_robot.scatter(base[-1], elbow[-1], s=100, marker='x',
                      color='black', zorder=5, label='end')

    ax_robot.set_title("Robot Coordinates (joint-angle space)")
    ax_robot.set_xlabel("base servo angle (deg)")
    ax_robot.set_ylabel("elbow servo angle (deg)")
    ax_robot.set_aspect("equal")
    ax_robot.grid(True)
    ax_robot.legend(fontsize=8)
    ax_robot.set_xlim(JOINT_MIN - 10, JOINT_MAX + 10)
    ax_robot.set_ylim(JOINT_MIN - 10, JOINT_MAX + 10)

    plt.tight_layout()
    plt.show(block=False)
    plt.pause(0.1)
    logger.info("Plot displayed.")
