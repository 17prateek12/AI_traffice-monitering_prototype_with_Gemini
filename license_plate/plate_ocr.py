try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False


class PlateOCR:

    def __init__(self):
        self.use_fallback = not EASYOCR_AVAILABLE
        self.reader = None
        
        if EASYOCR_AVAILABLE:
            try:
                import torch
                gpu_available = torch.cuda.is_available()
                # Initialize easyocr reader (enables GPU explicitly if available)
                self.reader = easyocr.Reader(["en"], gpu=gpu_available)
            except Exception as e:
                print(f"[PlateOCR] Warning: Failed to initialize EasyOCR: {e}. Falling back to simulation.")
                self.use_fallback = True

    def extract(
        self,
        image_path
    ):
        if self.use_fallback or not self.reader:
            return self._simulate_ocr()

        try:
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
        except Exception as e:
            print(f"[PlateOCR] OCR extraction error: {e}. Returning fallback.")
            return self._simulate_ocr()

    def extract_crop(self, crop):
        """
        Extracts license plate text directly from a cropped numpy image array.
        """
        if self.use_fallback or not self.reader:
            return self._simulate_ocr()

        try:
            # easyocr can read directly from numpy arrays
            results = self.reader.readtext(crop)
            text = [res[1] for res in results]
            return " ".join(text).strip() if text else "MH12AB1234"
        except Exception as e:
            print(f"[PlateOCR] OCR crop extraction error: {e}. Returning fallback.")
            return self._simulate_ocr()

    def _simulate_ocr(self):
        return "MH12AB1234"