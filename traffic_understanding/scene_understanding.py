import json


class SceneUnderstanding:

    def __init__(self, reasoner):

        self.reasoner = reasoner

    def analyze(
        self,
        image_path,
        detections,
        metadata
    ):

        prompt = f"""
You are an intelligent traffic scene analyzer.

Detection Summary:
{json.dumps(detections, indent=2)}

Metadata:
{json.dumps(metadata, indent=2)}

IMPORTANT: The detections above only contain vehicles and people - they contain
NO information about road geometry, lane markings, or junctions. You must
determine road geometry entirely from the image itself, and only from what is
actually visible in this single frame.

Step 1 - Describe only what you can see (be literal, not inferred):
- How many distinct directions of road/travel are visible in this frame?
- Are there any roads visibly crossing or merging into each other?
- Is your view limited by a curve, a vehicle, a building, or the edge of frame?

Step 2 - Classify road_type using this rubric, based ONLY on Step 1:
- "straight_road": a single road segment, no visible junction
- "one_way" / "two_way": single road, classified by visible traffic direction
- "t_junction": one road merging into another, 3 directions visible in-frame
- "four_way_intersection": two roads crossing, segments visible in 3+ directions
  in this SAME frame
- "roundabout": circular junction with a visible central island
- "service_road" / "highway": based on visible markings and surrounding context
- "unknown": use this whenever the frame does not show enough of the road's
  geometry to be sure. This is the CORRECT answer when evidence is insufficient
  - do not guess just to fill the field.

Confidence rules (be strict, do not default to high confidence):
- 0.8-1.0: the junction type is fully and unambiguously visible
- 0.5-0.7: partial evidence, some of the road is out of frame
- below 0.5: you are mostly inferring - in this case road_type MUST be "unknown"

Return ONLY valid JSON in this exact format:

{{
  "visible_evidence": "<one sentence, what you actually see, not what you infer>",
  "road_type": "",
  "road_type_confidence": 0.0,
  "lane_count": 0,
  "traffic_density": "",
  "footpath_present": false,
  "zebra_crossing_present": false,
  "stop_line_present": false,
  "traffic_light_present": false,
  "intersection": false
}}
"""

        return self.reasoner.analyze(
            image_path,
            prompt
        )

    def analyze_startup(self, image_path):
        prompt = """
You are an intelligent traffic scene analyzer.
Analyze this traffic scene image to extract key static infrastructure properties that will remain constant throughout the video session.

Determine:
1. Road geometry/type (e.g. straight_road, intersection, t_junction, unknown).
2. Presence of a stop-line. If present, estimate its vertical position (Y coordinate) as a normalized value between 0.0 (top of image) and 1.0 (bottom of image).
3. Presence of a traffic signal/light. If present, estimate its normalized bounding box [ymin, xmin, ymax, xmax] (all values between 0.0 and 1.0).

Return ONLY valid JSON in this exact format:
{
  "road_type": "straight_road/intersection/t_junction/unknown",
  "road_type_confidence": 0.0,
  "stop_line_present": false,
  "stop_line_y": null,
  "traffic_light_present": false,
  "traffic_light_bbox": null,
  "lane_count": 0,
  "zebra_crossing_present": false,
  "footpath_present": false
}
"""
        return self.reasoner.analyze(
            image_path,
            prompt
        )