def detect_signal_state(
        detections
):

    for detection in detections:

        if (
            detection["label"]
            ==
            "traffic light"
        ):

            return {

                "present":
                True,

                "state":
                "unknown"
            }

    return {

        "present":
        False,

        "state":
        "unknown"
    }