import json

def parse_gemini_json(response_text):
    """
    Cleans up the markdown code blocks (if any) and parses the JSON response from Gemini.
    """
    if not response_text:
        return {}
        
    cleaned = response_text.strip()
    
    # Strip markdown headers if they are present
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
        
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
        
    cleaned = cleaned.strip()
    
    try:
        return json.loads(cleaned)
    except Exception as e:
        print(f"[JSON Parser] Error parsing JSON: {e}")
        print(f"[JSON Parser] Raw string: {response_text}")
        return {}
