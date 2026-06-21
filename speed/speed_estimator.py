import math


class SpeedEstimator:

    def __init__(self):

        self.history = {}

        self.pixel_to_meter = 0.05

        self.fps = 30

    def update(
        self,
        tracks
    ):

        speeds = []

        for track in tracks:

            track_id = track["track_id"]

            x1, y1, x2, y2 = track["bbox"]

            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2

            if track_id not in self.history:

                self.history[
                    track_id
                ] = (cx, cy)

                continue

            prev_x, prev_y = self.history[
                track_id
            ]

            distance_pixels = math.sqrt(
                (cx - prev_x) ** 2 +
                (cy - prev_y) ** 2
            )

            distance_meters = (
                distance_pixels
                *
                self.pixel_to_meter
            )

            speed_mps = (
                distance_meters
                *
                self.fps
            )

            speed_kmph = (
                speed_mps
                *
                3.6
            )

            self.history[
                track_id
            ] = (
                cx,
                cy
            )

            speeds.append({

                "track_id":
                track_id,

                "speed":
                round(
                    speed_kmph,
                    2
                )
            })

        return speeds