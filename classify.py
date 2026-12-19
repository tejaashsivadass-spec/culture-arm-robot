import logging

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# PLUS (a cross) and TRIANGLE are told apart on two independent signals:
#   - vertex count: a cross approximates to many corners, a triangle to 3.
#   - solidity (contour area / convex-hull area): a cross is deeply concave,
#     a triangle is fully convex (~1.0).
PLUS_SOLIDITY_THRESHOLD = 0.85
PLUS_MIN_VERTICES = 8

TRIANGLE_VERTICES = 3

CIRCLE_CIRCULARITY_THRESHOLD = 0.75
SQUARE_ASPECT_TOLERANCE = 0.15
# 2% of perimeter was too tight: a small pen-stroke/paper-texture kink on
# one edge of an otherwise real triangle registered as a spurious 4th
# vertex (misread as RECTANGLE). 4% smooths that out while staying well
# below what would erase a real rectangle corner or collapse PLUS's cross.
APPROX_EPSILON_FACTOR = 0.04


def classify_shape(contour):
    contour = np.asarray(contour, dtype=np.float32)

    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, True)
    if area <= 0 or perimeter <= 0:
        logger.warning("Contour has zero area/perimeter, cannot classify.")
        return None

    hull = cv2.convexHull(contour)
    hull_area = cv2.contourArea(hull)
    solidity = area / hull_area if hull_area > 0 else 1.0
    circularity = 4 * np.pi * area / (perimeter ** 2)

    epsilon = APPROX_EPSILON_FACTOR * perimeter
    approx = cv2.approxPolyDP(contour.reshape(-1, 1, 2), epsilon, True)
    vertices = len(approx)

    _, _, w, h = cv2.boundingRect(contour)
    aspect_ratio = w / h if h > 0 else 0

    logger.info(
        "Shape features: vertices=%d solidity=%.2f circularity=%.2f aspect=%.2f",
        vertices, solidity, circularity, aspect_ratio,
    )

    is_plus = vertices >= PLUS_MIN_VERTICES and solidity < PLUS_SOLIDITY_THRESHOLD
    is_triangle = vertices == TRIANGLE_VERTICES

    if is_plus:
        logger.info(
            "Classified as PLUS: concave cross (%d vertices, solidity=%.2f < %.2f).",
            vertices, solidity, PLUS_SOLIDITY_THRESHOLD,
        )
        return "PLUS"

    if is_triangle:
        logger.info(
            "Classified as TRIANGLE: 3-vertex polygon (solidity=%.2f).",
            solidity,
        )
        return "TRIANGLE"

    if vertices == 4:
        if abs(1.0 - aspect_ratio) <= SQUARE_ASPECT_TOLERANCE:
            return "SQUARE"
        return "RECTANGLE"

    if circularity > CIRCLE_CIRCULARITY_THRESHOLD:
        return "CIRCLE"

    logger.warning("Contour did not match any known shape.")
    return None
