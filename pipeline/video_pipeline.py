import cv2
import os
import json
from datetime import datetime
from PIL import Image

from detectors.yolo_detector import YOLODetector
from detectors.object_parser import parse_detections
from tracking.tracker import VehicleTracker
from motion.direction_estimator import DirectionEstimator
from speed.speed_estimator import SpeedEstimator
from lanes.wrong_side_detector import detect_wrong_side
from traffic_signals.red_light_violation import detect_red_light_violation
from traffic_signals.signal_detector import detect_signal_state_hsv
from traditional.rules_engine import detect_violations as detect_violations_traditional
from traffic_understanding.metadata_builder import build_metadata
from hybrid.llm_reasoner import GeminiReasoner
from traffic_understanding.scene_understanding import SceneUnderstanding
from violations.violation_engine import ViolationEngine
from evidence.evidence_generator import generate_evidence
from detectors.crop_classifier import CropClassifier
from utils.json_parser import parse_gemini_json
from license_plate.plate_detector import PlateDetector
from license_plate.plate_ocr import PlateOCR

VEHICLE_LABELS = {"car", "motorcycle", "bus", "truck", "auto-rickshaw", "e-rickshaw"}

def is_valid_person(box):
    x1, y1, x2, y2 = box
    width = x2 - x1
    height = y2 - y1
    return width >= 20 and height >= 40

def generate_tracked_scene_graph(tracks, detections):
    """
    Builds a scene graph using tracked vehicles (retaining tracking IDs)
    and detected persons.
    """
    vehicles = [t for t in tracks if t["label"] in VEHICLE_LABELS]
    persons = [
        d for d in detections
        if d["label"] == "person" and is_valid_person(d["bbox"])
    ]

    scene_graph = {"vehicles": []}

    for vehicle in vehicles:
        scene_graph["vehicles"].append({
            "vehicle_id": f"{vehicle['label']}_{vehicle['track_id']}",
            "type": vehicle["label"],
            "bbox": vehicle["bbox"],
            "rider_count": 0,
            "riders": [],
            "rider_details": []
        })

    # Map persons (riders) to tracked vehicles based on bbox overlap
    for person_idx, person in enumerate(persons):
        best_vehicle_idx = None
        best_score = 0.0

        for v_idx, vehicle in enumerate(vehicles):
            # Calculate overlap ratio
            px1, py1, px2, py2 = person["bbox"]
            vx1, vy1, vx2, vy2 = vehicle["bbox"]

            x_left = max(px1, vx1)
            y_top = max(py1, vy1)
            x_right = min(px2, vx2)
            y_bottom = min(py2, vy2)

            if x_right > x_left and y_bottom > y_top:
                intersection = (x_right - x_left) * (y_bottom - y_top)
                person_area = (px2 - px1) * (py2 - py1)
                overlap = intersection / person_area if person_area > 0 else 0.0
            else:
                overlap = 0.0

            if overlap > best_score:
                best_score = overlap
                best_vehicle_idx = v_idx

        if best_vehicle_idx is not None and best_score > 0.20:
            scene_graph["vehicles"][best_vehicle_idx]["rider_count"] += 1
            scene_graph["vehicles"][best_vehicle_idx]["riders"].append(f"person_{person_idx+1}")
            scene_graph["vehicles"][best_vehicle_idx]["rider_details"].append({
                "rider_id": f"person_{person_idx+1}",
                "bbox": person["bbox"]
            })

    return scene_graph


class VideoPipeline:
    def __init__(self):
        import torch
        print("\n" + "="*50)
        print("GPU/CUDA SANITY CHECK")
        print(f"CUDA Available: {torch.cuda.is_available()}")
        print(f"GPU Count: {torch.cuda.device_count()}")
        if torch.cuda.is_available():
            print(f"GPU Device: {torch.cuda.get_device_name(0)}")
        print("="*50 + "\n")

        self.detector = YOLODetector()
        self.tracker = VehicleTracker()
        self.direction_estimator = DirectionEstimator()
        self.speed_estimator = SpeedEstimator()
        self.reasoner = GeminiReasoner()
        self.scene_engine = SceneUnderstanding(self.reasoner)
        self.violation_engine = ViolationEngine(self.reasoner)
        self.crop_classifier = CropClassifier()
        self.plate_detector = PlateDetector()
        self.plate_ocr = PlateOCR()

        # Caching static elements
        self.startup_cached = False
        self.road_type = "unknown"
        self.stop_line_y = None
        self.traffic_light_bbox = None

    def initialize_startup_cache(self, frame):
        """
        Runs scene understanding on the first frame to extract static infrastructure layout.
        """
        temp_path = "data/processed/temp_first_frame.jpg"
        os.makedirs(os.path.dirname(temp_path), exist_ok=True)
        cv2.imwrite(temp_path, frame)

        print("\n[Startup Cache] Analyzing scene layout with Gemini...")
        response = self.scene_engine.analyze_startup(temp_path)
        
        try:
            cleaned = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(cleaned)
            self.road_type = data.get("road_type", "unknown")
            
            # Map normalized Y stop-line coordinate to actual pixels
            h, w = frame.shape[:2]
            norm_y = data.get("stop_line_y")
            if norm_y is not None:
                self.stop_line_y = int(norm_y * h)
                print(f"[Startup Cache] Stop line cached at Y: {self.stop_line_y}px")
            
            # Map normalized traffic light bbox to actual pixels [x1, y1, x2, y2]
            bbox = data.get("traffic_light_bbox")
            if bbox is not None and len(bbox) == 4:
                ymin, xmin, ymax, xmax = bbox
                self.traffic_light_bbox = [
                    int(xmin * w),
                    int(ymin * h),
                    int(xmax * w),
                    int(ymax * h)
                ]
                print(f"[Startup Cache] Traffic signal cached at box: {self.traffic_light_bbox}")
                
            print(f"[Startup Cache] Road Type: {self.road_type}")
        except Exception as e:
            print(f"[Startup Cache] Warning: Failed to parse startup JSON: {e}")
            print(f"[Startup Cache] Raw response: {response}")

        self.startup_cached = True
        try:
            os.remove(temp_path)
        except Exception:
            pass

    def run_frame(self, frame):
        """
        Processes a single video frame. Returns tracking states,
        current scene graph, and detected violations.
        """
        h, w = frame.shape[:2]
        
        # 1. Start-up cache initialization
        if not self.startup_cached:
            self.initialize_startup_cache(frame)

        # 2. YOLO Object Detection
        yolo_results = self.detector.detect_frame(frame)
        detections = parse_detections(yolo_results)

        # 3. Object Tracking
        tracks = self.tracker.update(detections, frame=frame)

        # 4. Motion / Speed Estimation
        directions = self.direction_estimator.update(tracks)
        speeds = self.speed_estimator.update(tracks)

        # Merge speed information into tracks
        speed_map = {s["track_id"]: s["speed"] for s in speeds}
        for track in tracks:
            track["speed"] = speed_map.get(track["track_id"], 0.0)

        # 5. Build Scene Graph
        scene_graph = generate_tracked_scene_graph(tracks, detections)

        # Run License Plate OCR for all tracked vehicles
        for vehicle in scene_graph["vehicles"]:
            v_id = vehicle["vehicle_id"]
            vx1, vy1, vx2, vy2 = vehicle["bbox"]
            
            vx1 = max(0, min(vx1, w - 1))
            vy1 = max(0, min(vy1, h - 1))
            vx2 = max(0, min(vx2, w - 1))
            vy2 = max(0, min(vy2, h - 1))
            
            plate_text = "MH12AB1234"
            if vx2 - vx1 >= 10 and vy2 - vy1 >= 10:
                v_crop = frame[vy1:vy2, vx1:vx2]
                
                # Try finding a plate
                plate_detections = self.plate_detector.detect_frame(v_crop)
                plate_crop = None
                
                # Check parsed detections for plate bounding box
                if plate_detections and len(plate_detections) > 0 and len(plate_detections[0].boxes) > 0:
                    box = plate_detections[0].boxes[0]
                    px1, py1, px2, py2 = map(int, box.xyxy[0].tolist())
                    
                    ax1 = max(0, min(vx1 + px1, w - 1))
                    ay1 = max(0, min(vy1 + py1, h - 1))
                    ax2 = max(0, min(vx1 + px2, w - 1))
                    ay2 = max(0, min(vy1 + py2, h - 1))
                    
                    if ax2 - ax1 >= 2 and ay2 - ay1 >= 2:
                        plate_crop = frame[ay1:ay2, ax1:ax2]
                else:
                    # Bottom-center heuristic crop
                    vw = vx2 - vx1
                    vh = vy2 - vy1
                    px1 = int(vw * 0.15)
                    py1 = int(vh * 0.65)
                    px2 = int(vw * 0.85)
                    py2 = int(vh * 0.95)
                    
                    ax1 = max(0, min(vx1 + px1, w - 1))
                    ay1 = max(0, min(vy1 + py1, h - 1))
                    ax2 = max(0, min(vx1 + px2, w - 1))
                    ay2 = max(0, min(vy1 + py2, h - 1))
                    
                    if ax2 - ax1 >= 2 and ay2 - ay1 >= 2:
                        plate_crop = frame[ay1:ay2, ax1:ax2]
                
                if plate_crop is not None and plate_crop.size > 0:
                    plate_text = self.plate_ocr.extract_crop(plate_crop)
                    
            vehicle["plate"] = plate_text
            
            # Map plate text back to the list of tracks for visualization drawing
            track_id_str = v_id.split("_")[-1]
            for track in tracks:
                if str(track["track_id"]) == track_id_str:
                    track["plate"] = plate_text
                    break

        metadata = build_metadata(scene_graph)

        # Merge additional metadata fields (speed)
        for item in metadata:
            track_id = item["vehicle_id"].split("_")[-1]
            for track in tracks:
                if str(track["track_id"]) == track_id:
                    item["speed"] = track["speed"]
                    break

        # 6. Run Violations
        violations = []

        # --- Tier 1: Deterministic HSV & Occupancy Rules ---

        # Rule 6a. Triple Riding Check
        for vehicle in scene_graph["vehicles"]:
            if vehicle["type"] == "motorcycle" and vehicle["rider_count"] > 2:
                violations.append({
                    "vehicle_id": vehicle["vehicle_id"],
                    "type": "Triple Riding",
                    "confidence": 0.95,
                    "source": "Tier 1 - Rule Engine"
                })

        # Rule 6b. Wrong Side Driving Check
        wrong_side_ids = detect_wrong_side(directions)
        ws_ids = {item["track_id"] for item in wrong_side_ids}
        for vehicle in scene_graph["vehicles"]:
            track_id_str = vehicle["vehicle_id"].split("_")[-1]
            try:
                track_id = int(track_id_str)
            except ValueError:
                track_id = track_id_str

            if track_id in ws_ids:
                violations.append({
                    "vehicle_id": vehicle["vehicle_id"],
                    "type": "Wrong Side Driving",
                    "confidence": 0.80,
                    "source": "Tier 1 - Rule Engine"
                })

        # Rule 6c. Signal HSV Extraction & Red Light Violation Check
        signal_state = "unknown"
        # Find active traffic light bbox: YOLO bbox overrides Gemini cached bbox
        active_light_bbox = None
        for det in detections:
            if det["label"] == "traffic light":
                active_light_bbox = det["bbox"]
                break
        
        if active_light_bbox is None:
            active_light_bbox = self.traffic_light_bbox

        if active_light_bbox is not None:
            signal_state = detect_signal_state_hsv(frame, active_light_bbox)

        # Rule 6d. Red Light/Stop Line Violation Check
        if signal_state == "red" and self.stop_line_y is not None:
            for vehicle in scene_graph["vehicles"]:
                x1, y1, x2, y2 = vehicle["bbox"]
                # If vehicle bottom passes stop line y
                if y2 > self.stop_line_y:
                    violations.append({
                        "vehicle_id": vehicle["vehicle_id"],
                        "type": "Red Light / Stop Line Crossing",
                        "confidence": 0.90,
                        "source": "Tier 1 - Rule Engine"
                    })

        # --- Tier 2 & Tier 3: Local Crop Classifier & Gated Gemini Crops ---
        for vehicle in scene_graph["vehicles"]:
            v_type = vehicle["type"]
            v_id = vehicle["vehicle_id"]
            rider_details = vehicle.get("rider_details", [])
            
            if not rider_details:
                continue
                
            # A. Helmet Check (Motorcycle only)
            if v_type == "motorcycle":
                for rider in rider_details:
                    rx1, ry1, rx2, ry2 = rider["bbox"]
                    rx1 = max(0, min(rx1, w - 1))
                    ry1 = max(0, min(ry1, h - 1))
                    rx2 = max(0, min(rx2, w - 1))
                    ry2 = max(0, min(ry2, h - 1))
                    
                    if rx2 - rx1 < 2 or ry2 - ry1 < 2:
                        continue
                        
                    crop = frame[ry1:ry2, rx1:rx2]
                    status, confidence = self.crop_classifier.classify_crop(crop, "helmet")
                    
                    if confidence >= 0.60:
                        if status == "missing":
                            violations.append({
                                "vehicle_id": v_id,
                                "type": "Helmet Non Compliance",
                                "confidence": confidence,
                                "source": "Tier 2 - Crop Classifier"
                            })
                    else:
                        print(f"[Tier 3 Fallback] Gating Gemini on rider crop for helmet status (Tier 2 confidence: {confidence})...")
                        temp_crop_path = f"data/processed/temp_helmet_{v_id}.jpg"
                        os.makedirs(os.path.dirname(temp_crop_path), exist_ok=True)
                        cv2.imwrite(temp_crop_path, crop)
                        
                        gemini_res = self.violation_engine.analyze_crop(
                            temp_crop_path,
                            "motorcycle",
                            "Helmet Non Compliance"
                        )
                        
                        gemini_data = parse_gemini_json(gemini_res)
                        if gemini_data.get("violation_detected", False):
                            violations.append({
                                "vehicle_id": v_id,
                                "type": "Helmet Non Compliance",
                                "confidence": gemini_data.get("confidence", 0.90),
                                "source": "Tier 3 - Gemini Crop Reasoner"
                            })
                            
                        try:
                            os.remove(temp_crop_path)
                        except Exception:
                            pass

            # B. Seatbelt Check (Car/Truck/Bus only)
            if v_type in ["car", "truck", "bus"]:
                driver = rider_details[0]  # Assume first rider matched is driver
                rx1, ry1, rx2, ry2 = driver["bbox"]
                rx1 = max(0, min(rx1, w - 1))
                ry1 = max(0, min(ry1, h - 1))
                rx2 = max(0, min(rx2, w - 1))
                ry2 = max(0, min(ry2, h - 1))
                
                if rx2 - rx1 >= 2 and ry2 - ry1 >= 2:
                    crop = frame[ry1:ry2, rx1:rx2]
                    status, confidence = self.crop_classifier.classify_crop(crop, "seatbelt")
                    
                    if confidence >= 0.60:
                        if status == "missing":
                            violations.append({
                                "vehicle_id": v_id,
                                "type": "Seatbelt Non Compliance",
                                "confidence": confidence,
                                "source": "Tier 2 - Crop Classifier"
                            })
                    else:
                        print(f"[Tier 3 Fallback] Gating Gemini on driver crop for seatbelt status (Tier 2 confidence: {confidence})...")
                        temp_crop_path = f"data/processed/temp_seatbelt_{v_id}.jpg"
                        os.makedirs(os.path.dirname(temp_crop_path), exist_ok=True)
                        cv2.imwrite(temp_crop_path, crop)
                        
                        gemini_res = self.violation_engine.analyze_crop(
                            temp_crop_path,
                            v_type,
                            "Seatbelt Non Compliance"
                        )
                        
                        gemini_data = parse_gemini_json(gemini_res)
                        if gemini_data.get("violation_detected", False):
                            violations.append({
                                "vehicle_id": v_id,
                                "type": "Seatbelt Non Compliance",
                                "confidence": gemini_data.get("confidence", 0.90),
                                "source": "Tier 3 - Gemini Crop Reasoner"
                            })
                            
                        try:
                            os.remove(temp_crop_path)
                        except Exception:
                            pass

            # C. Phone Usage Check (All vehicles with at least 1 rider/driver)
            driver = rider_details[0]
            rx1, ry1, rx2, ry2 = driver["bbox"]
            rx1 = max(0, min(rx1, w - 1))
            ry1 = max(0, min(ry1, h - 1))
            rx2 = max(0, min(rx2, w - 1))
            ry2 = max(0, min(ry2, h - 1))
            
            if rx2 - rx1 >= 2 and ry2 - ry1 >= 2:
                crop = frame[ry1:ry2, rx1:rx2]
                status, confidence = self.crop_classifier.classify_crop(crop, "phone")
                
                if confidence >= 0.60:
                    if status == "present":
                        violations.append({
                            "vehicle_id": v_id,
                            "type": "Mobile Phone Usage While Driving",
                            "confidence": confidence,
                            "source": "Tier 2 - Crop Classifier"
                        })
                else:
                    print(f"[Tier 3 Fallback] Gating Gemini on driver crop for phone usage (Tier 2 confidence: {confidence})...")
                    temp_crop_path = f"data/processed/temp_phone_{v_id}.jpg"
                    os.makedirs(os.path.dirname(temp_crop_path), exist_ok=True)
                    cv2.imwrite(temp_crop_path, crop)
                    
                    gemini_res = self.violation_engine.analyze_crop(
                        temp_crop_path,
                        v_type,
                        "Mobile Phone Usage While Driving"
                    )
                    
                    gemini_data = parse_gemini_json(gemini_res)
                    if gemini_data.get("violation_detected", False):
                        violations.append({
                            "vehicle_id": v_id,
                            "type": "Mobile Phone Usage While Driving",
                            "confidence": gemini_data.get("confidence", 0.90),
                            "source": "Tier 3 - Gemini Crop Reasoner"
                        })
                        
                    try:
                        os.remove(temp_crop_path)
                    except Exception:
                        pass

        return {
            "tracks": tracks,
            "scene_graph": scene_graph,
            "metadata": metadata,
            "signal_state": signal_state,
            "violations": violations
        }
