import os
import torch
from ultralytics import YOLO

class YOLODetector:
    def __init__(self):
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        weights_path = os.path.join(root_dir, "yolo11n.pt")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = YOLO(weights_path)

    def detect(self, image_path):
        results = self.model(image_path, device=self.device)
        return results    

    def detect_frame(self, frame):
        results = self.model(frame, device=self.device)
        return results