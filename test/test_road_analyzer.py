from traffic_understanding.road_analyzer import (
    RoadAnalyzer
)

IMAGE_PATH = "data/input/test1.jpg"

analyzer = RoadAnalyzer()

road_info = analyzer.analyze(
    IMAGE_PATH
)

print("\nRoad Information\n")

print(road_info)