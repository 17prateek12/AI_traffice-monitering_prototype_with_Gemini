import cv2
import numpy as np


def detect_lanes(
        image_path
):

    image = cv2.imread(
        image_path
    )

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    blur = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    edges = cv2.Canny(
        blur,
        50,
        150
    )

    lines = cv2.HoughLinesP(

        edges,

        1,

        np.pi / 180,

        threshold=50,

        minLineLength=100,

        maxLineGap=50
    )

    lane_count = 0

    if lines is not None:

        lane_count = len(
            lines
        )

    return {

        "lane_count":
        lane_count,

        "lines":
        lines
    }