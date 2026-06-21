from google import genai
from PIL import Image


class GeminiReasoner:

    def __init__(self):

        self.client = genai.Client(
            vertexai=True,
            project="healthcare-mf",
            location="global"
        )

    def analyze(
        self,
        image_path,
        prompt
    ):

        image = Image.open(
            image_path
        )

        response = self.client.models.generate_content(

            model="gemini-2.5-flash",

            contents=[
                prompt,
                image
            ]
        )

        return response.text

    def analyze_multi(
        self,
        prompt,
        image_paths
    ):

        contents = [prompt]

        for image_path in image_paths:

            image = Image.open(
                image_path
            )

            contents.append(
                image
            )

        response = self.client.models.generate_content(

            model="gemini-2.5-flash",

            contents=contents
        )

        return response.text

# import json
# from google import genai
# from PIL import Image


# class GeminiReasoner:

#     def __init__(self):

#         self.client = genai.Client(
#             vertexai=True,
#             project="healthcare-mf",
#             location="global"
#         )

#     def analyze(
#         self,
#         image_path,
#         scene_graph
#     ):

#         image = Image.open(image_path)

#         prompt = f"""
# You are an expert traffic violation analyst.

# Analyze BOTH:

# 1. The image
# 2. The scene graph

# Scene Graph:

# {json.dumps(scene_graph, indent=2)}

# Possible Violations:

# - Helmet Non Compliance
# - Seatbelt Non Compliance
# - Triple Riding
# - Wrong Side Driving
# - Stop Line Violation
# - Red Light Violation
# - Illegal Parking

# Instructions:

# - Use image evidence whenever available.
# - Use scene graph relationships.
# - If uncertain, return 'Insufficient Evidence'.
# - Return valid JSON only.

# Expected Format:

# {{
#     "violations": [],
#     "reasoning": []
# }}
# """

#         response = self.client.models.generate_content(
#             model="gemini-2.5-flash",
#             contents=[
#                 prompt,
#                 image
#             ]
#         )

#         return response.text

# import json
# from google import genai
# from PIL import Image


# class GeminiReasoner:

#     def __init__(self, api_key):

#         genai.Client(
#             api_key=api_key
#         )

#         self.model = genai.GenerativeModel(
#             "gemini-2.5-flash"
#         )

#     def analyze(
#         self,
#         image_path,
#         scene_graph
#     ):

#         image = Image.open(
#             image_path
#         )

#         prompt = f"""
# You are an expert traffic violation analyst.

# Analyze BOTH:

# 1. The image
# 2. The scene graph

# Scene Graph:

# {json.dumps(scene_graph, indent=2)}

# Possible Violations:

# - Helmet Non Compliance
# - Seatbelt Non Compliance
# - Triple Riding
# - Wrong Side Driving
# - Stop Line Violation
# - Red Light Violation
# - Illegal Parking

# Rules:

# - Use image evidence whenever available.
# - Use scene graph relationships.
# - If uncertain, mark as "Insufficient Evidence".

# Return JSON only.

# Example:

# {{
#     "violations":[
#         {{
#             "type":"Helmet Non Compliance",
#             "confidence":0.82
#         }}
#     ],
#     "reasoning":[
#         "Motorcycle rider appears without helmet."
#     ]
# }}
# """

#         response = self.model.generate_content(
#             [prompt, image]
#         )

#         return response.text