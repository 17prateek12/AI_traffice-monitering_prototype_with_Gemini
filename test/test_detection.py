from detectors.yolo_detector import YOLODetector
from detectors.object_parser import parse_detections
from detectors.object_counter import count_objects

IMAGE_PATH = "data/input/test.jpg"

detector = YOLODetector()

results = detector.detect(IMAGE_PATH)

detections = parse_detections(results)

print("\nRaw Detections\n")
print(detections)

counts = count_objects(detections)

print("\nObject Counts\n")
print(counts)
# from detectors.yolo_detector import YOLODetector
# from detectors.object_parser import parse_detections

# IMAGE_PATH = "data/input/test.jpg"

# detector = YOLODetector()

# results = detector.detect(
#     IMAGE_PATH
# )

# detections = parse_detections(results)

# print("\nDetections\n")

# for item in detections:
#     print(item)