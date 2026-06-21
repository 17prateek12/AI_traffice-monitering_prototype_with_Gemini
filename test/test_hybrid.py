import os

from dotenv import load_dotenv

from detectors.yolo_detector import YOLODetector
from detectors.object_parser import parse_detections

from hybrid.scene_graph import generate_scene_graph
from hybrid.llm_reasoner import GeminiReasoner


# Load Environment Variables
load_dotenv()

# Input Image
IMAGE_PATH = "data/input/test.jpg"


def main():

    print("\n========== HYBRID PIPELINE ==========\n")

    # Step 1 - YOLO Detection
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

    # Step 2 - Scene Graph Generation
    scene_graph = generate_scene_graph(
        detections
    )

    print("\nScene Graph:\n")
    print(scene_graph)

    # Step 3 - Gemini Reasoning


    reasoner = GeminiReasoner()

    response = reasoner.analyze(
        IMAGE_PATH,
        scene_graph
    )

    print("\n========== GEMINI OUTPUT ==========\n")

    print(response)

    print("\n========== PIPELINE COMPLETED ==========\n")


if __name__ == "__main__":
    main()