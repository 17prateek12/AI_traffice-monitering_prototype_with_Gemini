def detect_triple_riding(
        metadata
):

    violations = []

    for vehicle in metadata:

        if (
            vehicle["vehicle_type"]
            ==
            "motorcycle"
        ):

            if (
                vehicle["rider_count"]
                > 2
            ):

                violations.append({

                    "vehicle_id":
                    vehicle["vehicle_id"],

                    "type":
                    "Triple Riding",

                    "confidence":
                    0.95
                })

    return violations