def detect_violations(scene_graph):

    violations = []

    for vehicle in scene_graph["vehicles"]:

        if vehicle["type"] == "motorcycle":

            if vehicle["rider_count"] > 2:

                violations.append({

                    "vehicle_id":
                    vehicle["vehicle_id"],

                    "violation":
                    "Triple Riding",

                    "confidence":
                    1.0
                })

    return violations