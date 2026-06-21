import cv2
import numpy as np


def detect_stop_line(
        image_path
):

    image = cv2.imread(
        image_path
    )

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    edges = cv2.Canny(
        gray,
        50,
        150
    )

    lines = cv2.HoughLinesP(

        edges,

        1,

        np.pi/180,

        100,

        minLineLength=100,

        maxLineGap=20
    )

    return lines