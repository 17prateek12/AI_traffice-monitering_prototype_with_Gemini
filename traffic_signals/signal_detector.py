import cv2
import numpy as np

def detect_signal_state(
        detections
):

    for detection in detections:

        if (
            detection["label"]
            ==
            "traffic light"
        ):

            return {

                "present":
                True,

                "state":
                "unknown"
            }

    return {

        "present":
        False,

        "state":
        "unknown"
    }

def detect_signal_state_hsv(frame, bbox):
    """
    Given a frame and a traffic light bbox [x1, y1, x2, y2],
    crop it, convert to HSV, and determine the active signal color.
    """
    x1, y1, x2, y2 = map(int, bbox)
    h, w = frame.shape[:2]
    x1 = max(0, min(x1, w - 1))
    y1 = max(0, min(y1, h - 1))
    x2 = max(0, min(x2, w - 1))
    y2 = max(0, min(y2, h - 1))
    
    if x2 - x1 < 2 or y2 - y1 < 2:
        return "unknown"
        
    crop = frame[y1:y2, x1:x2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    
    crop_h = y2 - y1
    top_third = hsv[0:int(crop_h/3), :]
    mid_third = hsv[int(crop_h/3):int(2*crop_h/3), :]
    bot_third = hsv[int(2*crop_h/3):, :]
    
    def count_bright_pixels(zone):
        if zone.size == 0:
            return 0
        # Check Value (brightness) and Saturation
        mask = (zone[:, :, 2] > 140) & (zone[:, :, 1] > 50)
        return np.sum(mask)
        
    red_score = count_bright_pixels(top_third)
    yellow_score = count_bright_pixels(mid_third)
    green_score = count_bright_pixels(bot_third)
    
    max_score = max(red_score, yellow_score, green_score)
    if max_score < 5:
        return "unknown"
        
    if max_score == red_score:
        return "red"
    elif max_score == yellow_score:
        return "yellow"
    else:
        return "green"