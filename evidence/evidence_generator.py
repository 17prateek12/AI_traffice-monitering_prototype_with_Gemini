import json
from datetime import datetime


def generate_evidence(
    violation,
    plate_number,
    image_path
):

    evidence = {

        "timestamp":
        str(
            datetime.now()
        ),

        "plate":
        plate_number,

        "violation":
        violation,

        "image":
        image_path
    }

    return evidence