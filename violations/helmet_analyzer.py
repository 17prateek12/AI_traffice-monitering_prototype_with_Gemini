import json


class HelmetAnalyzer:

    def __init__(self, reasoner):
        self.reasoner = reasoner

    def analyze(
        self,
        image_path,
        vehicle
    ):

        prompt = f"""
Inspect the motorcycle rider carefully.

Vehicle:

{json.dumps(vehicle, indent=2)}

Determine:

1. Helmet Present
2. Helmet Missing
3. Not Visible

Return JSON:

{{
    "helmet_status":"",
    "confidence":0.0
}}
"""

        return self.reasoner.analyze(
            image_path,
            prompt
        )