from ultralytics import YOLO

class SegmentationDetector:
    def __init__(self):
        self.model = YOLO("yolo11n-seg.pt")

    def segment(self,image_path):
        results = self.model(image_path)
        return results