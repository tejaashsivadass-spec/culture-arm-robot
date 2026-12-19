"""
Predefined joint-angle waypoints for each shape.

These are a manual MIRROR of the pen-down path each shape command traces in
CultureArm/SerialProtocol.cpp. They exist only so this pipeline can print
and plot what the robot is about to draw *before* it draws it.

They do NOT drive the robot: draw.py executes a shape by sending the
shape's name (e.g. "TRIANGLE") as a single serial command, and the
firmware replays its own copy of these exact, calibrated coordinates.
If the firmware's calibrated values ever change, update this file to
match -- this file must never be treated as the source of truth.
"""

import logging

logger = logging.getLogger(__name__)

PREDEFINED_COORDINATES = {
    "PLUS": [
        (90, 145, 60, 60),
        (90, 140, 50, 70),
        (90, 135, 40, 70),
        (80, 135, 40, 70),
        (90, 135, 40, 70),
        (100, 135, 40, 70),
        (90, 135, 40, 70),
        (90, 135, 35, 70),
        (90, 135, 30, 70),
    ],
    "TRIANGLE": [
        (90, 145, 60, 60),
        (84, 135, 30, 68),
        (96, 135, 30, 70),
        (90, 145, 60, 60),
    ],
    "SQUARE": [
        (90, 140, 50, 70),
        (70, 140, 50, 70),
        (70, 160, 50, 70),
        (90, 160, 50, 70),
        (90, 140, 50, 70),
    ],
    "RECTANGLE": [
        (105, 140, 50, 70),
        (75, 140, 50, 70),
        (75, 135, 30, 70),
        (105, 135, 30, 70),
        (105, 140, 50, 70),
    ],
    "CIRCLE": [
        (90, 150, 90, 90),
        (85, 147, 82, 85),
        (80, 142, 72, 75),
        (80, 135, 50, 60),
        (82, 132, 38, 55),
        (90, 130, 30, 60),
        (98, 132, 38, 55),
        (100, 135, 50, 60),
        (100, 142, 72, 75),
        (95, 147, 82, 85),
        (90, 150, 90, 90),
    ],
}


def get_predefined_coordinates(shape_name):
    coords = PREDEFINED_COORDINATES.get(shape_name)
    if coords is None:
        raise ValueError(f"No predefined coordinates for shape '{shape_name}'")
    logger.info("Loaded %d predefined points for %s.", len(coords), shape_name)
    return coords
