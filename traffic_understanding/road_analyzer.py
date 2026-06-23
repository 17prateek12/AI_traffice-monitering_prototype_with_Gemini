import os
from ultralytics import YOLO


import torch

class RoadAnalyzer:

    def __init__(self):
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        weights_path = os.path.join(root_dir, "yolo11n.pt")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = YOLO(weights_path)


    def analyze(self, image_path):

        results = self.model(image_path, device=self.device)

        result = results[0]

        road_info = {

            "traffic_light_present": False,

            "traffic_light_count": 0,

            "intersection": False,

            "road_type": "unknown",

            "lane_count": 0,

            "zebra_crossing_present": False
        }

        traffic_light_count = 0

        for box in result.boxes:

            cls_id = int(box.cls[0])

            label = result.names[cls_id]

            if label == "traffic light":

                traffic_light_count += 1

        road_info["traffic_light_count"] = (
            traffic_light_count
        )

        road_info["traffic_light_present"] = (
            traffic_light_count > 0
        )

        return road_info