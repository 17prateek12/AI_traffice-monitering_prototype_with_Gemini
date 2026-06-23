import sys
import os
# Add the parent directory to sys.path so it runs from anywhere
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import cv2
import json
from pipeline.video_pipeline import VideoPipeline

IMAGE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "input", "test5.mp4"))

def main():
    print("========== TESTING VIDEO PIPELINE (PHASES 1 & 2) ==========\n")

    # Read the first frame from the video file, or fall back to an image if that fails
    cap = cv2.VideoCapture(IMAGE_PATH)
    ret, frame = cap.read()
    cap.release()

    if not ret or frame is None:
        FALLBACK_IMAGE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "input", "test2.jpg"))
        frame = cv2.imread(FALLBACK_IMAGE)

    if frame is None:
        print(f"Error: Unable to load test video or image")
        return

    pipeline = VideoPipeline()

    # Process frame 1 (triggers startup cache & DeepSORT tracker initialization)
    print("--- Frame 1 Analysis ---")
    res1 = pipeline.run_frame(frame)
    
    print("\nTracks:")
    for track in res1["tracks"]:
        print(f"  Track ID: {track['track_id']}, Label: {track['label']}, BBox: {track['bbox']}, Plate: {track.get('plate', 'UNKNOWN')}")

    print("\nScene Graph Vehicles:")
    for vehicle in res1["scene_graph"]["vehicles"]:
        print(f"  ID: {vehicle['vehicle_id']}, Type: {vehicle['type']}, Riders: {vehicle['riders']}")

    print("\nSignal State (HSV):")
    print(f"  State: {res1['signal_state']}")

    print("\nViolations Detected (Rule Engine):")
    for violation in res1["violations"]:
        print(f"  Vehicle: {violation['vehicle_id']}, Type: {violation['type']}, Conf: {violation['confidence']}, Source: {violation['source']}")

    # Process frame 2 (reuse cached startup details)
    print("\n--- Frame 2 Analysis (Using Cached Setup) ---")
    res2 = pipeline.run_frame(frame)
    print(f"Startup cached is now: {pipeline.startup_cached}")
    print(f"Cached road type: {pipeline.road_type}")
    print(f"Cached stop line Y: {pipeline.stop_line_y}")
    print(f"Cached traffic light bbox: {pipeline.traffic_light_bbox}")

if __name__ == "__main__":
    main()
