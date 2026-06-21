import json


class ViolationEngine:

    def __init__(self, reasoner):

        self.reasoner = reasoner

    def analyze(
        self,
        image_path,
        scene_graph,
        metadata,
        scene_info
    ):

        prompt = f"""
You are an expert traffic violation officer.

Analyze:

1. Image
2. Scene Graph
3. Vehicle Metadata
4. Road Scene Information

Scene Graph:

{json.dumps(scene_graph, indent=2)}

Vehicle Metadata:

{json.dumps(metadata, indent=2)}

Road Information:

{scene_info}

Possible Violations:

- Helmet Non Compliance
- Seatbelt Non Compliance
- Triple Riding
- Wrong Side Driving
- Stop Line Violation
- Red Light Violation
- Illegal Parking
- Mobile Phone Usage While Driving

Instructions:

- Use image evidence first.
- Use metadata second.
- Use scene graph relationships.
- Do not hallucinate.
- If uncertain lower confidence.

Return JSON only.

Format:

{{
    "violations":[
        {{
            "vehicle_id":"",
            "type":"",
            "confidence":0.0
        }}
    ],
    "reasoning":[]
}}
"""

        result = self.reasoner.analyze(
            image_path,
            prompt
        )

        return result

# import json


# class ViolationEngine:

#     def __init__(self, reasoner):

#         self.reasoner = reasoner

#     def analyze(
#         self,
#         image_path,
#         scene_graph,
#         metadata,
#         scene_info
#     ):

#         prompt = f"""
# You are an expert traffic law analyst.

# Analyze the image together with:

# 1. Scene Graph
# 2. Vehicle Metadata
# 3. Road Scene Information

# Scene Graph:

# {json.dumps(scene_graph, indent=2)}

# Metadata:

# {json.dumps(metadata, indent=2)}

# Scene Information:

# {json.dumps(scene_info, indent=2)}

# Detect:

# - Helmet Non Compliance
# - Seatbelt Non Compliance
# - Triple Riding
# - Wrong Side Driving
# - Stop Line Violation
# - Red Light Violation
# - Illegal Parking
# - Mobile Phone Usage While Driving

# Return ONLY JSON:

# {{
#   "violations":[
#     {{
#       "vehicle_id":"",
#       "type":"",
#       "confidence":0.0
#     }}
#   ],
#   "reasoning":[]
# }}
# """

#         response = self.reasoner.analyze(
#             image_path,
#             prompt
#         )

#         return response