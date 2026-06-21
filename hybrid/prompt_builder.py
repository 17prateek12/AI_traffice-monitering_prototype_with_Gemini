from config.violation_rules import (
    VIOLATIONS
)

import json


def build_prompt(scene_graph):

    violations = "\n".join(
        [
            f"{i+1}. {v}"
            for i, v in enumerate(VIOLATIONS)
        ]
    )

    prompt = f"""
You are an expert traffic violation analyst.

Analyze the following traffic scene.

Scene Graph:

{json.dumps(scene_graph, indent=2)}

Possible Violations:

{violations}

Instructions:

- Use the scene graph.
- If information is missing, say "Insufficient Evidence".
- Explain your reasoning.
- Return JSON only.

Example:

{{
  "violations": [],
  "reasoning": []
}}
"""

    return prompt