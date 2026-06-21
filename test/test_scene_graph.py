from detectors.yolo_detector import YOLODetector
from detectors.object_parser import parse_detections

from hybrid.scene_graph import (
    generate_scene_graph
)

IMAGE_PATH = "data/input/test.jpg"

detector = YOLODetector()

results = detector.detect(
    IMAGE_PATH
)

detections = parse_detections(
    results
)

scene_graph = generate_scene_graph(
    detections
)

print("\nScene Graph\n")

print(scene_graph)