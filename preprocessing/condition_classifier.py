import cv2
import numpy as np


def classify_conditions(image):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    brightness = np.mean(gray)

    blur_score = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    conditions = []

    if brightness < 70:
        conditions.append("low_light")

    if brightness > 200:
        conditions.append("over_exposed")

    if blur_score < 100:
        conditions.append("blur")

    return conditions