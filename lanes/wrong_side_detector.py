def detect_wrong_side(
        directions
):

    if len(
        directions
    ) < 3:
        return []

    positive = 0
    negative = 0

    for d in directions:

        if d["dx"] > 0:
            positive += 1
        else:
            negative += 1

    dominant = (
        1
        if positive > negative
        else -1
    )

    violations = []

    for d in directions:

        if dominant == 1:

            if d["dx"] < 0:

                violations.append({

                    "track_id":
                    d["track_id"],

                    "type":
                    "Wrong Side Driving",

                    "confidence":
                    0.8
                })

        else:

            if d["dx"] > 0:

                violations.append({

                    "track_id":
                    d["track_id"],

                    "type":
                    "Wrong Side Driving",

                    "confidence":
                    0.8
                })

    return violations