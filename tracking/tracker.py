from deep_sort_realtime.deepsort_tracker import DeepSort


class VehicleTracker:

    def __init__(self):

        self.tracker = DeepSort(
            max_age=20
        )

    def update(
        self,
        detections,
        frame=None
    ):

        tracks_input = []

        for det in detections:

            label = det["label"]

            if label not in [
                "car",
                "truck",
                "bus",
                "motorcycle"
            ]:
                continue

            x1, y1, x2, y2 = det["bbox"]

            tracks_input.append(
                (
                    [x1, y1, x2 - x1, y2 - y1],
                    det["confidence"],
                    label
                )
            )

        tracks = self.tracker.update_tracks(
            tracks_input,
            frame=frame
        )


        results = []

        for track in tracks:

            if not track.is_confirmed():
                continue

            ltrb = track.to_ltrb()

            results.append({

                "track_id":
                track.track_id,

                "bbox":
                list(
                    map(
                        int,
                        ltrb
                    )
                ),

                "label":
                track.det_class
            })

        return results