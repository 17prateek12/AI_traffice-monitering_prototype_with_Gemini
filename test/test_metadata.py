from detectors.yolo_detector import (
    YOLODetector
)

from detectors.object_parser import (
    parse_detections
)

from hybrid.scene_graph import (
    generate_scene_graph
)

from traffic_understanding.metadata_builder import (
    build_metadata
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

metadata = build_metadata(
    scene_graph
)

print("\nMetadata\n")

for item in metadata:
    print(item)