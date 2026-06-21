import json


class PhoneAnalyzer:

    def __init__(self, reasoner):
        self.reasoner = reasoner

    def analyze(
        self,
        image_path,
        vehicle
    ):

        prompt = f"""
Inspect the driver/rider.

Vehicle:

{json.dumps(vehicle, indent=2)}

Determine:

1. Mobile Phone Present
2. Mobile Phone Absent
3. Not Visible

Return JSON:

{{
    "phone_status":"",
    "confidence":0.0
}}
"""

        return self.reasoner.analyze(
            image_path,
            prompt
        )