from detectors.yolo_detector import YOLODetector
from detectors.object_parser import parse_detections

from hybrid.llm_reasoner import GeminiReasoner

from traffic_understanding.metadata_builder import (
    build_metadata
)

from hybrid.scene_graph import (
    generate_scene_graph
)

from traffic_understanding.scene_understanding import (
    SceneUnderstanding
)

IMAGE_PATH = "data/input/test1.jpg"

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

reasoner = GeminiReasoner()

scene_understanding = (
    SceneUnderstanding(
        reasoner
    )
)

response = scene_understanding.analyze(
    IMAGE_PATH,
    detections,
    metadata
)

print("\nScene Understanding\n")
print(response)