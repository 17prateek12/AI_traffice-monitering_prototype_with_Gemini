import math


VEHICLE_LABELS = {
    "car",
    "motorcycle",
    "bus",
    "truck",
    "auto-rickshaw",
    "e-rickshaw"
}


def get_box_center(box):

    x1, y1, x2, y2 = box

    return (
        (x1 + x2) / 2,
        (y1 + y2) / 2
    )


def calculate_distance(box1, box2):

    x1, y1 = get_box_center(box1)
    x2, y2 = get_box_center(box2)

    return math.sqrt(
        (x1 - x2) ** 2 +
        (y1 - y2) ** 2
    )


def calculate_overlap_ratio(
        person_box,
        vehicle_box
):

    px1, py1, px2, py2 = person_box
    vx1, vy1, vx2, vy2 = vehicle_box

    x_left = max(px1, vx1)
    y_top = max(py1, vy1)

    x_right = min(px2, vx2)
    y_bottom = min(py2, vy2)

    if x_right < x_left:
        return 0.0

    if y_bottom < y_top:
        return 0.0

    intersection = (
        (x_right - x_left)
        *
        (y_bottom - y_top)
    )

    person_area = (
        (px2 - px1)
        *
        (py2 - py1)
    )

    if person_area == 0:
        return 0.0

    return intersection / person_area


def is_valid_person(box):

    x1, y1, x2, y2 = box

    width = x2 - x1
    height = y2 - y1

    if width < 20:
        return False

    if height < 40:
        return False

    return True


def generate_scene_graph(
        detections
):

    vehicles = [
        d for d in detections
        if d["label"] in VEHICLE_LABELS
    ]

    persons = [
        d for d in detections
        if d["label"] == "person"
        and is_valid_person(
            d["bbox"]
        )
    ]

    scene_graph = {
        "vehicles": []
    }

    label_counter = {}

    for vehicle in vehicles:

        label = vehicle["label"]

        label_counter[label] = (
            label_counter.get(
                label,
                0
            ) + 1
        )

        scene_graph[
            "vehicles"
        ].append({

            "vehicle_id":
            f"{label}_{label_counter[label]}",

            "type":
            label,

            "bbox":
            vehicle["bbox"],

            "rider_count":
            0,

            "riders":
            []
        })

    for person_idx, person in enumerate(persons):

        best_vehicle = None
        best_score = 0

        for vehicle_idx, vehicle in enumerate(vehicles):

            overlap = calculate_overlap_ratio(
                person["bbox"],
                vehicle["bbox"]
            )

            if overlap > best_score:

                best_score = overlap
                best_vehicle = vehicle_idx

        if (
            best_vehicle is not None
            and
            best_score > 0.20
        ):

            scene_graph[
                "vehicles"
            ][best_vehicle][
                "rider_count"
            ] += 1

            scene_graph[
                "vehicles"
            ][best_vehicle][
                "riders"
            ].append(
                f"person_{person_idx+1}"
            )

    return scene_graph

# import math


# def get_box_center(box):

#     x1, y1, x2, y2 = box

#     center_x = (x1 + x2) / 2
#     center_y = (y1 + y2) / 2

#     return center_x, center_y


# def calculate_distance(box1, box2):

#     x1, y1 = get_box_center(box1)

#     x2, y2 = get_box_center(box2)

#     return math.sqrt(
#         (x1 - x2) ** 2 +
#         (y1 - y2) ** 2
#     )


# def calculate_overlap_ratio(
#     person_box,
#     vehicle_box
# ):

#     xA = max(
#         person_box[0],
#         vehicle_box[0]
#     )

#     yA = max(
#         person_box[1],
#         vehicle_box[1]
#     )

#     xB = min(
#         person_box[2],
#         vehicle_box[2]
#     )

#     yB = min(
#         person_box[3],
#         vehicle_box[3]
#     )

#     inter_area = max(
#         0,
#         xB - xA
#     ) * max(
#         0,
#         yB - yA
#     )

#     person_area = (
#         (person_box[2] - person_box[0]) *
#         (person_box[3] - person_box[1])
#     )

#     if person_area == 0:
#         return 0

#     return inter_area / person_area


# def is_person_inside_vehicle(
#     person_box,
#     vehicle_box
# ):

#     px, py = get_box_center(
#         person_box
#     )

#     x1, y1, x2, y2 = vehicle_box

#     return (
#         x1 <= px <= x2
#         and
#         y1 <= py <= y2
#     )


# def is_valid_person(person_box):

#     x1, y1, x2, y2 = person_box

#     width = x2 - x1
#     height = y2 - y1

#     area = width * height

#     return area > 2000

# VEHICLE_LABELS = {"motorcycle", "car", "bus", "truck", "auto-rickshaw", "scooty", "E-rickshaw"}

# def generate_scene_graph(detections):

#     vehicles_detected = [
#         d for d in detections if d["label"] in VEHICLE_LABELS
#     ]
#     persons = [
#         d for d in detections
#         if d["label"] == "person" and is_valid_person(d["bbox"])
#     ]

#     scene_graph = {"vehicles": []}
#     label_counters = {}

#     for vehicle in vehicles_detected:
#         label_counters[vehicle["label"]] = label_counters.get(vehicle["label"], 0) + 1
#         scene_graph["vehicles"].append({
#             "vehicle_id": f"{vehicle['label']}_{label_counters[vehicle['label']]}",
#             "type": vehicle["label"],
#             "bbox": vehicle["bbox"],
#             "rider_count": 0,
#             "riders": []
#         })

#     for person_idx, person in enumerate(persons):
#         nearest_vehicle = None
#         nearest_distance = float("inf")

#         for vehicle_idx, vehicle in enumerate(vehicles_detected):
#             overlap = calculate_overlap_ratio(person["bbox"], vehicle["bbox"])
#             inside = is_person_inside_vehicle(person["bbox"], vehicle["bbox"])

#             if overlap < 0.20 and not inside:
#                 continue

#             distance = calculate_distance(person["bbox"], vehicle["bbox"])
#             if distance < nearest_distance:
#                 nearest_distance = distance
#                 nearest_vehicle = vehicle_idx

#         if nearest_vehicle is not None:
#             scene_graph["vehicles"][nearest_vehicle]["rider_count"] += 1
#             scene_graph["vehicles"][nearest_vehicle]["riders"].append(f"person_{person_idx+1}")

#     return scene_graph


# def generate_scene_graph(detections):

#     motorcycles = []
#     persons = []

#     for detection in detections:

#         if detection["label"] == "motorcycle":

#             motorcycles.append(
#                 detection
#             )

#         elif detection["label"] == "person":

#             if is_valid_person(
#                 detection["bbox"]
#             ):
#                 persons.append(
#                     detection
#                 )

#     scene_graph = {
#         "vehicles": []
#     }

#     # Create vehicle nodes

#     for idx, motorcycle in enumerate(
#         motorcycles
#     ):

#         scene_graph["vehicles"].append({

#             "vehicle_id":
#             f"motorcycle_{idx+1}",

#             "type":
#             "motorcycle",

#             "bbox":
#             motorcycle["bbox"],

#             "rider_count":
#             0,

#             "riders":
#             []
#         })

#     # Assign riders

#     for person_idx, person in enumerate(
#         persons
#     ):

#         nearest_motorcycle = None
#         nearest_distance = float(
#             "inf"
#         )

#         for motorcycle_idx, motorcycle in enumerate(
#             motorcycles
#         ):

#             overlap = calculate_overlap_ratio(
#                 person["bbox"],
#                 motorcycle["bbox"]
#             )

#             inside = is_person_inside_vehicle(
#                 person["bbox"],
#                 motorcycle["bbox"]
#             )

#             # Must overlap OR center inside bike

#             if (
#                 overlap < 0.20
#                 and not inside
#             ):
#                 continue

#             distance = calculate_distance(
#                 person["bbox"],
#                 motorcycle["bbox"]
#             )

#             if distance < nearest_distance:

#                 nearest_distance = distance

#                 nearest_motorcycle = (
#                     motorcycle_idx
#                 )

#         if nearest_motorcycle is not None:

#             scene_graph["vehicles"][
#                 nearest_motorcycle
#             ][
#                 "rider_count"
#             ] += 1

#             scene_graph["vehicles"][
#                 nearest_motorcycle
#             ][
#                 "riders"
#             ].append(
#                 f"person_{person_idx+1}"
#             )

#     return scene_graph
# import math


# def get_box_center(box):
#     """
#     box = [x1, y1, x2, y2]
#     """

#     x1, y1, x2, y2 = box

#     center_x = (x1 + x2) / 2
#     center_y = (y1 + y2) / 2

#     return center_x, center_y


# def calculate_distance(box1, box2):

#     x1, y1 = get_box_center(box1)

#     x2, y2 = get_box_center(box2)

#     return math.sqrt(
#         (x1 - x2) ** 2 +
#         (y1 - y2) ** 2
#     )


# def generate_scene_graph(detections):

#     motorcycles = []
#     persons = []

#     for detection in detections:

#         if detection["label"] == "motorcycle":
#             motorcycles.append(detection)

#         elif detection["label"] == "person":
#             persons.append(detection)

#     scene_graph = {
#         "vehicles": []
#     }

#     # Create motorcycle entries

#     for idx, motorcycle in enumerate(motorcycles):

#         scene_graph["vehicles"].append({

#             "vehicle_id":
#             f"motorcycle_{idx+1}",

#             "type":
#             "motorcycle",

#             "bbox":
#             motorcycle["bbox"],

#             "rider_count":
#             0,

#             "riders":
#             []
#         })

#     # Assign each person to nearest motorcycle

#     for person_idx, person in enumerate(persons):

#         nearest_motorcycle = None
#         nearest_distance = float("inf")

#         for motorcycle_idx, motorcycle in enumerate(motorcycles):

#             distance = calculate_distance(
#                 person["bbox"],
#                 motorcycle["bbox"]
#             )

#             if distance < nearest_distance:

#                 nearest_distance = distance

#                 nearest_motorcycle = motorcycle_idx

#         # Assign rider

#         if nearest_motorcycle is not None:

#             scene_graph["vehicles"][
#                 nearest_motorcycle
#             ]["rider_count"] += 1

#             scene_graph["vehicles"][
#                 nearest_motorcycle
#             ]["riders"].append(
#                 f"person_{person_idx+1}"
#             )

#     return scene_graph

# def point_inside_box(point, box):
#     """
#     point = (x, y)

#     box = [x1, y1, x2, y2]
#     """

#     x, y = point

#     x1, y1, x2, y2 = box

#     return (
#         x1 <= x <= x2 and
#         y1 <= y <= y2
#     )


# def get_person_center(person_bbox):

#     x1, y1, x2, y2 = person_bbox

#     center_x = (x1 + x2) / 2
#     center_y = (y1 + y2) / 2

#     return center_x, center_y


# def generate_scene_graph(detections):

#     motorcycles = []
#     persons = []

#     for detection in detections:

#         if detection["label"] == "motorcycle":
#             motorcycles.append(detection)

#         elif detection["label"] == "person":
#             persons.append(detection)

#     scene_graph = {
#         "vehicles": []
#     }

#     for idx, motorcycle in enumerate(motorcycles):

#         rider_count = 0

#         motorcycle_box = motorcycle["bbox"]

#         riders = []

#         for person_idx, person in enumerate(persons):

#             person_center = get_person_center(
#                 person["bbox"]
#             )

#             if point_inside_box(
#                 person_center,
#                 motorcycle_box
#             ):
#                 rider_count += 1

#                 riders.append(
#                     f"person_{person_idx+1}"
#                 )

#         scene_graph["vehicles"].append({

#             "vehicle_id":
#             f"motorcycle_{idx+1}",

#             "type":
#             "motorcycle",

#             "rider_count":
#             rider_count,

#             "riders":
#             riders
#         })

#     return scene_graph