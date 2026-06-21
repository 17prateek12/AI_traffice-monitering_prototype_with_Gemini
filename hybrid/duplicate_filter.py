def calculate_iou(boxA, boxB):

    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])

    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])

    inter_area = max(
        0,
        xB - xA
    ) * max(
        0,
        yB - yA
    )

    area_a = (
        boxA[2] - boxA[0]
    ) * (
        boxA[3] - boxA[1]
    )

    area_b = (
        boxB[2] - boxB[0]
    ) * (
        boxB[3] - boxB[1]
    )

    union = (
        area_a +
        area_b -
        inter_area
    )

    if union == 0:
        return 0

    return inter_area / union


def remove_duplicate_people(
    detections
):

    persons = [
        d for d in detections
        if d["label"] == "person"
    ]

    filtered = []

    for person in persons:

        duplicate = False

        for existing in filtered:

            iou = calculate_iou(
                person["bbox"],
                existing["bbox"]
            )

            if iou > 0.50:

                duplicate = True
                break

        if not duplicate:
            filtered.append(person)

    non_persons = [
        d for d in detections
        if d["label"] != "person"
    ]

    return (
        non_persons +
        filtered
    )