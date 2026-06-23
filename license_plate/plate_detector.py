import os
import torch
from ultralytics import YOLO


class PlateDetector:

    def __init__(self):
        self.use_fallback = True
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        weights_path = "best_plate.pt"
        if os.path.exists(weights_path):
            try:
                self.model = YOLO(weights_path)
                self.use_fallback = False
            except Exception as e:
                print(f"[PlateDetector] Warning: Failed to load {weights_path}: {e}. Running in fallback mode.")
        else:
            print(f"[PlateDetector] Note: {weights_path} not found. Using bottom-center cropping heuristic for license plates.")

    def detect(
        self,
        image_path
    ):
        if self.use_fallback or not self.model:
            return []
        return self.model(
            image_path,
            device=self.device
        )

    def detect_frame(self, frame):
        if self.use_fallback or not self.model:
            return []
        return self.model(frame, device=self.device)