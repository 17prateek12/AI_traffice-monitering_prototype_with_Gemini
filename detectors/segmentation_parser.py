def parse_segments(
        results,
        confidence_threshold=0.25
):

    result = results[0]

    segments = []

    if result.masks is None:
        return segments

    for i, box in enumerate(
        result.boxes
    ):

        confidence = float(
            box.conf[0]
        )

        if (
            confidence
            <
            confidence_threshold
        ):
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

        mask = (
            result
            .masks
            .xy[i]
            .tolist()
        )

        segments.append({

            "label":
            label,

            "confidence":
            round(
                confidence,
                3
            ),

            "bbox":
            bbox,

            "mask":
            mask
        })

    return segments

# def parse_segments(results):

#     result = results[0]

#     segments = []

#     if result.masks is None:
#         return segments

#     for i, box in enumerate(result.boxes):

#         cls_id = int(box.cls[0])

#         segments.append({

#             "label": result.names[cls_id],

#             "confidence":
#             round(float(box.conf[0]),3),

#             "bbox":
#             list(map(int, box.xyxy[0].tolist())),

#             "mask":
#             result.masks.xy[i].tolist()
#         })

#     return segments