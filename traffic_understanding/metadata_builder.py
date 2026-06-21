def build_metadata(
        scene_graph
):

    metadata = []

    for vehicle in scene_graph[
        "vehicles"
    ]:

        metadata.append({

            "vehicle_id":
            vehicle[
                "vehicle_id"
            ],

            "vehicle_type":
            vehicle[
                "type"
            ],

            "rider_count":
            vehicle[
                "rider_count"
            ],

            "helmet_status":
            "unknown",

            "helmet_confidence":
            0.0,

            "phone_status":
            "unknown",

            "phone_confidence":
            0.0,

            "seatbelt_status":
            "unknown",

            "seatbelt_confidence":
            0.0,

            "lane_status":
            "unknown",

            "signal_status":
            "unknown",

            "road_type":
            "unknown",

            "speed":
            None,

            "parking_status":
            "unknown",

            "confidence":
            0.0
        })

    return metadata