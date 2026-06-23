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

def draw_video_frame(
    frame,
    tracks,
    violations,
    stop_line_y=None,
    signal_state="unknown"
):
    """
    Draws tracking and violation overlays on a video frame.
    
    tracks: list of dicts: {"track_id": ..., "bbox": ..., "label": ..., "speed": ...}
    violations: list of dicts: {"vehicle_id": ..., "type": ..., "confidence": ..., "source": ...}
    """
    annotated = frame.copy()
    h, w = annotated.shape[:2]

    # 1. Draw stop line
    if stop_line_y is not None:
        cv2.line(annotated, (0, stop_line_y), (w, stop_line_y), (0, 0, 255), 2)
        cv2.putText(
            annotated,
            "STOP LINE",
            (10, stop_line_y - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 255),
            1,
            cv2.LINE_AA
        )

    # 2. Draw traffic signal state overlay (top-right corner)
    signal_colors = {
        "red": (0, 0, 255),
        "yellow": (0, 255, 255),
        "green": (0, 255, 0),
        "unknown": (128, 128, 128)
    }
    color = signal_colors.get(signal_state.lower(), (128, 128, 128))
    cv2.circle(annotated, (w - 30, 30), 15, color, -1)
    cv2.circle(annotated, (w - 30, 30), 15, (0, 0, 0), 2)
    cv2.putText(
        annotated,
        f"SIGNAL: {signal_state.upper()}",
        (w - 180, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )

    # Map violations to vehicle IDs for faster lookup
    violation_map = {}
    for v in violations:
        v_id = v["vehicle_id"]
        if v_id not in violation_map:
            violation_map[v_id] = []
        violation_map[v_id].append(v)

    # 3. Draw tracked vehicles
    for track in tracks:
        track_id = track["track_id"]
        label = track["label"]
        x1, y1, x2, y2 = track["bbox"]
        speed = track.get("speed", 0.0)
        
        # Determine tracking label format in scene graph (e.g. motorcycle_1, car_3)
        vehicle_id = f"{label}_{track_id}"
        
        vehicle_violations = violation_map.get(vehicle_id, [])
        has_violation = len(vehicle_violations) > 0
        
        # Color: Red for violation, Green for clear
        box_color = (0, 0, 255) if has_violation else (0, 255, 0)
        
        # Draw bounding box
        cv2.rectangle(annotated, (x1, y1), (x2, y2), box_color, 2)
        
        # Extract plate text if cached (or default simulation value if plate not read)
        plate_str = track.get("plate", "MH12AB1234")
        
        # Construct label overlay text
        display_text = f"ID:{track_id} {label.upper()}"
        if speed > 0:
            display_text += f" | {speed:.1f} km/h"
        display_text += f" | {plate_str}"

        # Draw box header text background
        (text_w, text_h), baseline = cv2.getTextSize(display_text, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        cv2.rectangle(annotated, (x1, y1 - text_h - 12), (x1 + text_w + 10, y1), box_color, -1)
        
        # Draw box header text
        cv2.putText(
            annotated,
            display_text,
            (x1 + 5, y1 - 6),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            1,
            cv2.LINE_AA
        )
        
        # Draw list of violations under the box
        if has_violation:
            y_offset = y2 + 15
            for i, v in enumerate(vehicle_violations):
                v_type = v["type"]
                v_conf = v["confidence"]
                v_src = v.get("source", "Rule Engine")
                v_text = f"* {v_type} ({v_conf:.2f}) [{v_src}]"
                cv2.putText(
                    annotated,
                    v_text,
                    (x1, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.4,
                    (0, 0, 255),
                    1,
                    cv2.LINE_AA
                )
                y_offset += 15

    return annotated