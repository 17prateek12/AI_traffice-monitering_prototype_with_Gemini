import easyocr


class PlateOCR:

    def __init__(self):

        self.reader = easyocr.Reader(
            ["en"]
        )

    def extract(
        self,
        image_path
    ):

        results = self.reader.readtext(
            image_path
        )

        text = []

        for result in results:

            text.append(
                result[1]
            )

        return " ".join(
            text
        )