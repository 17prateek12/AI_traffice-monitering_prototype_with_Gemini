from collections import defaultdict


class DirectionEstimator:

    def __init__(self):

        self.history = defaultdict(
            list
        )

    def update(
        self,
        tracks
    ):

        directions = []

        for track in tracks:

            track_id = track[
                "track_id"
            ]

            x1, y1, x2, y2 = track[
                "bbox"
            ]

            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2

            self.history[
                track_id
            ].append(
                (cx, cy)
            )

            if len(
                self.history[
                    track_id
                ]
            ) < 2:
                continue

            start = self.history[
                track_id
            ][0]

            end = self.history[
                track_id
            ][-1]

            dx = end[0] - start[0]
            dy = end[1] - start[1]

            directions.append({

                "track_id":
                track_id,

                "dx":
                dx,

                "dy":
                dy
            })

        return directions