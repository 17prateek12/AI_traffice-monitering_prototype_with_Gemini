import cv2


def draw_detections(
        image_path,
        detections,
        output_path
):

    image = cv2.imread(
        image_path
    )

    for detection in detections:

        label = detection["label"]

        confidence = detection[
            "confidence"
        ]

        x1, y1, x2, y2 = detection[
            "bbox"
        ]

        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        cv2.putText(
            image,
            f"{label}:{confidence:.2f}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            2
        )

    cv2.imwrite(
        output_path,
        image
    )

    return output_path