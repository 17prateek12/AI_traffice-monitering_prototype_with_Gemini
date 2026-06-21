import cv2


def enhance_image(image, conditions):

    enhanced = image.copy()

    if "low_light" in conditions:

        lab = cv2.cvtColor(
            enhanced,
            cv2.COLOR_BGR2LAB
        )

        l, a, b = cv2.split(lab)

        clahe = cv2.createCLAHE(
            clipLimit=3.0,
            tileGridSize=(8, 8)
        )

        l = clahe.apply(l)

        lab = cv2.merge((l, a, b))

        enhanced = cv2.cvtColor(
            lab,
            cv2.COLOR_LAB2BGR
        )

    return enhanced