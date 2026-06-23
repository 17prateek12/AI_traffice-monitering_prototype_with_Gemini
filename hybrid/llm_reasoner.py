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