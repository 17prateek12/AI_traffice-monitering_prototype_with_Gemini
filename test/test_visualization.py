from detectors.yolo_detector import YOLODetector
from detectors.object_parser import parse_detections

from visualization.draw_detections import (
    draw_detections
)

IMAGE_PATH = "data/input/test.jpg"

OUTPUT_PATH = (
    "data/processed/detection_output.jpg"
)

detector = YOLODetector()

results = detector.detect(
    IMAGE_PATH
)

detections = parse_detections(
    results
)

draw_detections(
    IMAGE_PATH,
    detections,
    OUTPUT_PATH
)

print(
    f"Saved: {OUTPUT_PATH}"
)