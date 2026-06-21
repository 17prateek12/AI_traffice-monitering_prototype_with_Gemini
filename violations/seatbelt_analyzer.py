import json


class SeatbeltAnalyzer:

    def __init__(self, reasoner):
        self.reasoner = reasoner

    def analyze(
        self,
        image_path,
        vehicle
    ):

        prompt = f"""
Inspect the vehicle driver.

Vehicle:

{json.dumps(vehicle, indent=2)}

Determine:

1. Seatbelt Present
2. Seatbelt Missing
3. Not Visible

Return JSON:

{{
    "seatbelt_status":"",
    "confidence":0.0
}}
"""

        return self.reasoner.analyze(
            image_path,
            prompt
        )