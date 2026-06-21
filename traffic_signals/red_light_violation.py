def detect_red_light_violation(
        signal_state,
        tracks
):

    violations = []

    if (
        signal_state["state"]
        !=
        "red"
    ):

        return violations

    for track in tracks:

        violations.append({

            "track_id":
            track["track_id"],

            "type":
            "Potential Red Light Violation",

            "confidence":
            0.70
        })

    return violations