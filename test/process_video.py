import sys
import os
# Add the parent directory to sys.path so it runs from anywhere
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import cv2
from pipeline.video_pipeline import VideoPipeline
from utils.visualizer import draw_video_frame

VIDEO_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "input", "test5.mp4"))
OUTPUT_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "outputs", "annotated_output.mp4"))

def process_video_file(video_path, output_path):
    if not os.path.exists(video_path):
        print(f"Error: Input video file not found at {video_path}")
        print("Please place a test video (e.g. 'test_video.mp4') inside 'data/input/' to test.")
        return

    # Open video capture
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return

    # Get video properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"Processing Video: {video_path}")
    print(f"Dimensions: {width}x{height} | FPS: {fps} | Total Frames: {total_frames}")

    # Setup Video Writer
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    # Initialize Video Pipeline
    pipeline = VideoPipeline()
    frame_count = 0

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_count += 1
            print(f"Processing Frame {frame_count}/{total_frames}...", end="\r")

            # Run 3-tier pipeline
            res = pipeline.run_frame(frame)

            # Draw annotations
            annotated_frame = draw_video_frame(
                frame=frame,
                tracks=res["tracks"],
                violations=res["violations"],
                stop_line_y=pipeline.stop_line_y,
                signal_state=res["signal_state"]
            )

            # Write annotated frame to output video
            out.write(annotated_frame)

        print(f"\nProcessing Completed! Annotated video saved to: {output_path}")

    finally:
        cap.release()
        out.release()

if __name__ == "__main__":
    process_video_file(VIDEO_PATH, OUTPUT_PATH)
