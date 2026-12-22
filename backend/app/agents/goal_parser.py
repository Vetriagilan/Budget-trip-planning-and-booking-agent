import re
import json
import httpx
from typing import Dict, Any
from app.config import settings

def parse_natural_goal(prompt: str) -> Dict[str, Any]:
    """
    Parses a user's natural language goal into structured constraints.
    Supports LLM extraction with fallback to deterministic NLP rule engine.
    """
    # 1. Try OpenAI API if key available
    if settings.OPENAI_API_KEY:
        try:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json"
            }
            system_prompt = """Extract travel parameters from the user's natural language request into JSON:
{
  "origin": string (default "Chennai"),
  "destination": string or null,
  "traveler_count": integer (total people including user, default 1),
  "budget": float (in currency units, default 5000),
  "currency": string (default "INR"),
  "duration": string (e.g., "1 day", "3 days"),
  "preferences": list of string tags (e.g. ["peaceful", "fun", "beach"]),
  "trip_type": string ("MICRO_TRIP", "DAY_TRIP", "DOMESTIC", "INTERNATIONAL")
} Return ONLY valid JSON."""
            payload = {
                "model": settings.OPENAI_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "response_format": {"type": "json_object"},
                "temperature": 0.1
            }
            res = httpx.post(url, headers=headers, json=payload, timeout=10.0)
            if res.status_code == 200:
                content = res.json()["choices"][0]["message"]["content"]
                return json.loads(content)
        except Exception:
            pass # Fall back to rule-based parser below

    # 2. Rule-based deterministic extraction
    prompt_lower = prompt.lower()
    
    # Extract Budget (e.g., ₹3,000, 3000, 25000 rs, rs 5000, 20k)
    budget = 5000.0
    budget_match = re.search(r'(?:₹|rs\.?|inr)?\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:k|thousand|rs|rupees|inr)?', prompt_lower)
    if budget_match:
        val_str = budget_match.group(1).replace(",", "")
        val = float(val_str)
        if "k" in budget_match.group(0):
            val *= 1000
        if val > 100:
            budget = val
            
    # Extract Traveler count (e.g., "two friends", "2 friends", "3 people", "solo")
    traveler_count = 1
    if "two friends" in prompt_lower or "2 friends" in prompt_lower or "3 of us" in prompt_lower:
        traveler_count = 3
    elif "friend" in prompt_lower or "2 people" in prompt_lower or "couple" in prompt_lower:
        traveler_count = 2
    elif "4 friends" in prompt_lower or "4 people" in prompt_lower or "family" in prompt_lower:
        traveler_count = 4

    # Extract Origin (e.g. "in Chennai", "from Delhi", "at Bangalore")
    origin = "Chennai"
    for city in ["Chennai", "Delhi", "Mumbai", "Bangalore", "Kolkata", "Hyderabad", "Goa", "Pondicherry"]:
        if city.lower() in prompt_lower:
            if f"from {city.lower()}" in prompt_lower or f"in {city.lower()}" in prompt_lower or f"at {city.lower()}" in prompt_lower:
                origin = city
                break
            elif origin == "Chennai":
                origin = city

    # Extract Destination if explicitly requested
    destination = None
    if "to goa" in prompt_lower or "in goa" in prompt_lower:
        destination = "Goa"
    elif "to pondicherry" in prompt_lower or "in pondicherry" in prompt_lower or "pondy" in prompt_lower:
        destination = "Pondicherry"
    elif "to delhi" in prompt_lower or "in delhi" in prompt_lower:
        destination = "Delhi"

    # Duration & Trip Type
    duration = "1 day"
    trip_type = "DAY_TRIP"
    if "saturday" in prompt_lower or "sunday" in prompt_lower or "day trip" in prompt_lower or "1 day" in prompt_lower or "6 hours" in prompt_lower:
        duration = "1 day"
        trip_type = "DAY_TRIP" if budget > 2000 else "MICRO_TRIP"
    elif "4-day" in prompt_lower or "4 days" in prompt_lower or "weekend" in prompt_lower:
        duration = "4 days"
        trip_type = "DOMESTIC"

    # Extract Preferences
    preferences = []
    tags_map = {
        "peaceful": "peaceful",
        "fun": "fun",
        "beach": "beach",
        "heritage": "heritage",
        "food": "food",
        "nature": "nature",
        "adventure": "adventure",
        "relax": "relaxation",
        "party": "nightlife"
    }
    for key, tag in tags_map.items():
        if key in prompt_lower:
            preferences.append(tag)
    if not preferences:
        preferences = ["peaceful", "fun"]

    return {
        "origin": origin,
        "destination": destination,
        "traveler_count": traveler_count,
        "budget": budget,
        "currency": "INR",
        "duration": duration,
        "preferences": preferences,
        "trip_type": trip_type
    }
