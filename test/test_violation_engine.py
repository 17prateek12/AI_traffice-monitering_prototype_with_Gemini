import json

from detectors.yolo_detector import YOLODetector
from detectors.object_parser import parse_detections

from hybrid.scene_graph import generate_scene_graph
from hybrid.llm_reasoner import GeminiReasoner

from traffic_understanding.metadata_builder import (
    build_metadata
)

from traffic_understanding.scene_understanding import (
    SceneUnderstanding
)

from violations.violation_engine import (
    ViolationEngine
)


IMAGE_PATH = "data/input/test2.jpg"


def main():

    print("\n========== TRAFFIC VIOLATION PIPELINE ==========\n")

    # STEP 1
    detector = YOLODetector()

    results = detector.detect(
        IMAGE_PATH
    )

    detections = parse_detections(
        results
    )

    print("Detections:\n")

    for detection in detections:
        print(detection)

    # STEP 2
    scene_graph = generate_scene_graph(
        detections
    )

    print("\nScene Graph:\n")
    print(scene_graph)

    # STEP 3
    metadata = build_metadata(
        scene_graph
    )

    print("\nMetadata:\n")

    for item in metadata:
        print(item)

    # STEP 4
    reasoner = GeminiReasoner()

    scene_understanding = (
        SceneUnderstanding(
            reasoner
        )
    )

    scene_response = (
        scene_understanding.analyze(
            IMAGE_PATH,
            detections,
            metadata
        )
    )

    print("\nScene Understanding:\n")
    print(scene_response)

    # Convert Gemini JSON string

    try:

        cleaned = (
            scene_response
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        scene_info = json.loads(
            cleaned
        )

    except Exception:

        scene_info = {
            "road_type": "unknown"
        }

    # STEP 5
    violation_engine = (
        ViolationEngine(
            reasoner
        )
    )

    violation_response = (
        violation_engine.analyze(
            IMAGE_PATH,
            scene_graph,
            metadata,
            scene_info
        )
    )

    print("\nViolations:\n")
    print(violation_response)

    print(
        "\n========== PIPELINE COMPLETED ==========\n"
    )


if __name__ == "__main__":
    main()