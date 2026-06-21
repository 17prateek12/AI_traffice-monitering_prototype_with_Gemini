from detectors.yolo_detector import (
    YOLODetector
)

from detectors.object_parser import (
    parse_detections
)

from hybrid.scene_graph import (
    generate_scene_graph
)

from hybrid.llm_reasoner import (
    GeminiReasoner
)

from traffic_understanding.metadata_builder import (
    build_metadata
)

from traffic_understanding.scene_understanding import (
    SceneUnderstanding
)

from violations.violation_engine import (
    ViolationEngine
)

from evidence.evidence_generator import (
    generate_evidence
)

from utils.visualizer import (
    draw_detections
)

from preprocessing.preprocess_pipeline import (
    run_preprocessing
)


IMAGE_PATH = "data/input/test3.jpg"

PROCESSED_PATH = (
    "data/processed/processed.jpg"
)


def main():

    print(
        "\n========== TRAFFIC VIOLATION PIPELINE ==========\n"
    )

    # ----------------------------------
    # PREPROCESSING
    # ----------------------------------

    preprocessing_report = run_preprocessing(
        IMAGE_PATH,
        PROCESSED_PATH
    )

    print("Preprocessing Report:\n")
    print(preprocessing_report)

    print(
        f"\nProcessed Image Saved: {PROCESSED_PATH}"
    )

    # ----------------------------------
    # YOLO DETECTION
    # ----------------------------------

    detector = YOLODetector()

    results = detector.detect(
        PROCESSED_PATH
    )

    detections = parse_detections(
        results
    )

    print("\nDetections:\n")

    for detection in detections:
        print(detection)

    # ----------------------------------
    # VISUALIZATION
    # ----------------------------------

    draw_detections(
        PROCESSED_PATH,
        detections,
        "outputs/detection_output.jpg"
    )

    # ----------------------------------
    # SCENE GRAPH
    # ----------------------------------

    scene_graph = generate_scene_graph(
        detections
    )

    print("\nScene Graph:\n")
    print(scene_graph)

    # ----------------------------------
    # METADATA
    # ----------------------------------

    metadata = build_metadata(
        scene_graph
    )

    print("\nMetadata:\n")

    for item in metadata:
        print(item)

    # ----------------------------------
    # GEMINI
    # ----------------------------------

    reasoner = GeminiReasoner()

    # ----------------------------------
    # SCENE UNDERSTANDING
    # ----------------------------------

    scene_engine = SceneUnderstanding(
        reasoner
    )

    scene_info = scene_engine.analyze(
        PROCESSED_PATH,
        detections,
        metadata
    )

    print("\nScene Understanding:\n")
    print(scene_info)

    # ----------------------------------
    # VIOLATION DETECTION
    # ----------------------------------

    violation_engine = ViolationEngine(
        reasoner
    )

    violations = violation_engine.analyze(
        PROCESSED_PATH,
        scene_graph,
        metadata,
        scene_info
    )

    print("\nViolations:\n")
    print(violations)

    # ----------------------------------
    # EVIDENCE
    # ----------------------------------

    evidence = generate_evidence(

        violation=violations,

        plate_number="UNKNOWN",

        image_path=PROCESSED_PATH
    )

    print("\nEvidence:\n")
    print(evidence)

    print(
        "\n========== PIPELINE COMPLETED ==========\n"
    )


if __name__ == "__main__":
    main()