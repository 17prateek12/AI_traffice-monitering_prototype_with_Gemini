import cv2
import numpy as np

def calculate_brightness(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return np.mean(gray)

def calculate_blur(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    return cv2.Laplacian(
        gray, cv2.CV_64F
    ).var()

def get_quality_report(image):

    brightness = calculate_brightness(image)
    blur_score = calculate_blur(image)

    return {
        "brightness": round(float(brightness), 2),
        "blur_score": round(float(blur_score), 2)
    }