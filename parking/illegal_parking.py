def detect_illegal_parking(
        tracks
):

    violations = []

    for track in tracks:

        if (
            track.get(
                "speed",
                0
            )
            <
            1
        ):

            violations.append({

                "track_id":
                track["track_id"],

                "type":
                "Potential Illegal Parking",

                "confidence":
                0.60
            })

    return violations