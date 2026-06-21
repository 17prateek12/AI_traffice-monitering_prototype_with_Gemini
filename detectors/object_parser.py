def parse_detections(results):

    detections = []

    result = results[0]

    for box in result.boxes:

        confidence = float(
            box.conf[0]
        )

        if confidence < 0.40:
            continue

        cls_id = int(
            box.cls[0]
        )

        label = result.names[
            cls_id
        ]

        bbox = list(
            map(
                int,
                box.xyxy[0].tolist()
            )
        )

        detections.append({

            "label":
            label,

            "confidence":
            round(
                confidence,
                3
            ),

            "bbox":
            bbox
        })

    return detections