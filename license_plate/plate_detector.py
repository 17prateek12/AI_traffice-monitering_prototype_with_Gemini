from ultralytics import YOLO


class PlateDetector:

    def __init__(self):

        self.model = YOLO(
            "best_plate.pt"
        )

    def detect(
        self,
        image_path
    ):

        return self.model(
            image_path
        )