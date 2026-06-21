from collections import Counter


def count_objects(detections):

    counter = Counter()

    for item in detections:
        counter[item["label"]] += 1

    return dict(counter)