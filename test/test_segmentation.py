from detectors.segmentation_detector import (
    SegmentationDetector
)

from detectors.segmentation_parser import (
    parse_segments
)

IMAGE_PATH = (
    "data/input/test1.jpg"
)

detector = (
    SegmentationDetector()
)

results = detector.segment(
    IMAGE_PATH
)

segments = parse_segments(
    results
)

print("\nSegments\n")

for segment in segments:

    print(segment)