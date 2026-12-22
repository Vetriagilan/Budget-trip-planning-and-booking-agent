import re
import json
import httpx
from typing import Dict, Any, List
from app.config import settings
from app.agents.tn_cities import TAMIL_NADU_COORDINATES, TN_CITY_ALIASES

KNOWN_CITIES: List[str] = sorted(set([
    *TAMIL_NADU_COORDINATES.keys(),
    "Ooty", "Munnar", "Bangalore", "Bengaluru", "Nandi Hills",
    "Coorg", "Chikmagalur", "Mysore", "Gokarna", "Kochi", "Alleppey",
    "Varkala", "Wayanad", "Hampi", "Hyderabad", "Ananthagiri Hills", "Srisailam",
    "Mumbai", "Pune", "Lonavala", "Alibaug", "Mahabaleshwar", "Matheran",
    "Goa", "Ahmedabad", "Delhi", "Agra", "Jaipur", "Udaipur", "Rishikesh",
    "Shimla", "Manali", "Varanasi", "Kolkata", "Digha", "Shantiniketan",
    "Sundarbans", "Darjeeling", "Colombo", "Bangkok", "Singapore", "Bali",
    "Dubai", "Kuala Lumpur", "Kathmandu", "Tirupati", "Mangalore", "Visakhapatnam"
]))

CITY_ALIASES: Dict[str, str] = {
    **TN_CITY_ALIASES,
    "bengaluru": "Bangalore",
    "blr": "Bangalore",
    "maa": "Chennai",
    "bom": "Mumbai",
    "del": "Delhi",
    "hyd": "Hyderabad",
    "ccu": "Kolkata",
    "allepy": "Alleppey",
    "alappuzha": "Alleppey",
    "cochin": "Kochi",
    "mysuru": "Mysore",
    "banaras": "Varanasi",
    "kashi": "Varanasi",
    "wayand": "Wayanad",
}


def classify_budget_tier(budget: float, traveler_count: int, days: int = 1) -> str:
    per_person_per_day = budget / max(traveler_count, 1) / max(days, 1)
    if per_person_per_day <= 1500:
        return "MICRO"
    if per_person_per_day <= 3500:
        return "BUDGET"
    if per_person_per_day <= 8500:
        return "MID_RANGE"
    return "LUXURY"


def _extract_days(prompt_lower: str) -> int:
    m = re.search(r'(\d+)\s*[- ]?(?:day|days|night|nights)\b', prompt_lower)
    if m:
        return max(1, min(14, int(m.group(1))))
    if "two week" in prompt_lower or "2 week" in prompt_lower:
        return 10
    if "week" in prompt_lower:
        return 7
    if "long weekend" in prompt_lower:
        return 3
    if "weekend" in prompt_lower:
        return 2
    if any(w in prompt_lower for w in ["saturday", "sunday", "day trip", "one day", "6 hours", "half day", "tomorrow"]):
        return 1
    return 1


def _extract_budget(prompt_lower: str) -> float:
    lakh_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:lakh|lakhs|lac|lacs)\b', prompt_lower)
    if lakh_match:
        return float(lakh_match.group(1)) * 100000.0

    explicit_matches = re.findall(
        r'(?:₹|rs\.?|inr)\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(k|thousand)?'
        r'|(\d+(?:,\d+)*(?:\.\d+)?)\s*(k|thousand|rs\.?|rupees|inr)\b',
        prompt_lower
    )
    for g1, u1, g2, u2 in explicit_matches:
        num_str = (g1 or g2).replace(",", "")
        unit = (u1 or u2 or "").lower()
        val = float(num_str)
        if unit in ("k", "thousand"):
            val *= 1000.0
        if val >= 200:
            return val

    for m in re.finditer(r'\b(\d{3,7}(?:,\d{3})*)\b', prompt_lower):
        val = float(m.group(1).replace(",", ""))
        if 500 <= val <= 10000000 and val not in (2024, 2025, 2026, 2027, 2028):
            return val

    return 5000.0


def _extract_cities(prompt_lower: str) -> Dict[str, Any]:
    origin = None
    destination = None

    candidates = [(c.lower(), c) for c in KNOWN_CITIES]
    for alias, canonical in CITY_ALIASES.items():
        candidates.append((alias, canonical))
    candidates.sort(key=lambda x: len(x[0]), reverse=True)

    for key, canonical in candidates:
        pat_origin = rf'\b(?:from|in|at|starting from|leaving|based in|near)\s+{re.escape(key)}\b'
        if re.search(pat_origin, prompt_lower):
            if origin is None:
                origin = canonical

    if origin is None:
        m_dyn = re.search(
            r'\b(?:from|starting from|leaving from|based in)\s+([a-z][a-z ]{2,22}?)(?=\s+(?:to|for|with|on|next|this|and|looking|want|budget|rs|₹|,|\.)|$)',
            prompt_lower
        )
        if m_dyn:
            cand = m_dyn.group(1).strip().title()
            if cand.lower() not in {"india", "tamil nadu", "tamilnadu", "kerala", "karnataka", "here", "home", "city"}:
                origin = cand

    for key, canonical in candidates:
        pat_dest = rf'\b(?:to|visit|explore|trip to|go to|going to|for|towards)\s+{re.escape(key)}\b'
        if re.search(pat_dest, prompt_lower):
            if canonical != origin and destination is None:
                destination = canonical

    if origin is None or destination is None:
        mentioned = []
        for key, canonical in candidates:
            if re.search(rf'\b{re.escape(key)}\b', prompt_lower) and canonical not in mentioned:
                mentioned.append(canonical)
        if origin is None and mentioned:
            origin = mentioned[0]
        if destination is None and len(mentioned) >= 2:
            for c in mentioned:
                if c != origin:
                    destination = c
                    break

    return {"origin": origin or "Chennai", "destination": destination}


def parse_natural_goal(prompt: str) -> Dict[str, Any]:
    """
    Parses a user's natural language goal into structured constraints.
    Supports LLM extraction with fallback to rich semantic rule engine.
    """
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
  "preferences": list of string tags matching the user's vibe (e.g. ["peaceful", "beach", "heritage", "food", "nature", "hill_station", "adventure", "party", "nightlife", "shopping", "luxury", "spirituality", "backwaters", "desert", "international", "cafe", "tea_gardens", "culture", "palaces"]),
  "trip_type": string ("MICRO_TRIP", "DAY_TRIP", "DOMESTIC", "INTERNATIONAL"),
  "budget_tier": string ("MICRO", "BUDGET", "MID_RANGE", "LUXURY")
} Do NOT include "budget" in preferences unless the user specifically asks for a cheap/low-budget/shoestring trip. Return ONLY valid JSON."""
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
                parsed = json.loads(res.json()["choices"][0]["message"]["content"])
                if not parsed.get("budget_tier"):
                    parsed["budget_tier"] = classify_budget_tier(
                        float(parsed.get("budget", 5000)),
                        int(parsed.get("traveler_count", 1)),
                        1
                    )
                return parsed
        except Exception:
            pass

    prompt_lower = prompt.lower()
    budget = _extract_budget(prompt_lower)

    traveler_count = 1
    num_friends = re.search(r'(\d+)\s*(?:friends?|people|travelers?|travellers?|pax|adults?|members?|persons?)', prompt_lower)
    if num_friends:
        n = int(num_friends.group(1))
        traveler_count = n + 1 if "friend" in num_friends.group(0) else n
    elif "two friends" in prompt_lower or "3 of us" in prompt_lower:
        traveler_count = 3
    elif "three friends" in prompt_lower or "4 of us" in prompt_lower:
        traveler_count = 4
    elif "four friends" in prompt_lower or "5 of us" in prompt_lower:
        traveler_count = 5
    elif any(w in prompt_lower for w in ["friend", "couple", "partner", "wife", "husband", "2 of us"]):
        traveler_count = 2
    elif "family" in prompt_lower:
        traveler_count = 4

    cities = _extract_cities(prompt_lower)
    origin = cities["origin"]
    destination = cities["destination"]

    days = _extract_days(prompt_lower)
    intl_names = {"bangkok", "dubai", "singapore", "bali", "colombo", "kuala lumpur", "kathmandu"}
    is_intl_prompt = (
        any(w in prompt_lower for w in ["international", "abroad", "overseas", "foreign", "outside india"])
        or (destination and destination.lower() in intl_names)
    )

    if is_intl_prompt:
        trip_type = "INTERNATIONAL"
        if days == 1:
            days = 4
    elif days == 1 and budget <= 2500:
        trip_type = "MICRO_TRIP"
    elif days == 1:
        trip_type = "DAY_TRIP"
    else:
        trip_type = "DOMESTIC"

    duration = f"{days} day" if days == 1 else f"{days} days"

    # Rich semantic intent extraction — NOTE: NEVER map plain word "budget" as a vibe tag!
    preferences: List[str] = []

    def add_tag(*tags: str):
        for t in tags:
            if t not in preferences:
                preferences.append(t)

    keyword_rules = [
        (["peaceful", "calm", "quiet", "serene", "tranquil", "chill", "slow"], ("peaceful",)),
        (["beach", "beaches", "coast", "coastal", "sea ", "ocean", "surf", "shore", "sand"], ("beach",)),
        (["hill station", "hill ", "hills", "mountain", "mountains", "misty", "valley", "peak", "ghats"], ("hill_station", "hills", "nature")),
        (["snow", "winter", "cold", "chilly", "alpine", "cool weather"], ("cool", "hill_station", "nature")),
        (["tea", "coffee", "estate", "plantation"], ("tea_gardens", "hill_station", "nature")),
        (["waterfall", "waterfalls", "forest", "jungle", "wildlife", "lake", "scenic", "greenery", "nature"], ("nature", "scenic")),
        (["heritage", "history", "historic", "historical", "ancient", "unesco", "monument", "monuments", "ruins", "fort", "architecture"], ("heritage", "monuments", "culture")),
        (["palace", "palaces", "royal", "royalty", "raja", "haveli"], ("palaces", "heritage")),
        (["temple", "temples", "spiritual", "spirituality", "yoga", "meditation", "ashram", "pilgrim", "sacred", "divine"], ("spirituality",)),
        (["food", "foodie", "culinary", "eat", "dining", "street food", "seafood", "biryani", "cuisine", "snacks"], ("food",)),
        (["cafe", "café", "cafes", "cafés", "bakery", "brunch", "roastery"], ("cafe", "food")),
        (["adventure", "trek", "trekking", "hiking", "hike", "rafting", "kayak", "camp", "camping", "paragliding", "thrill", "sports"], ("adventure",)),
        (["party", "nightlife", "club", "clubs", "pub", "bar", "music", "dance", "dj"], ("party", "nightlife", "fun")),
        (["fun", "exciting", "vibrant", "lively", "entertainment"], ("fun",)),
        (["relax", "relaxing", "relaxation", "spa", "wellness", "resort", "retreat", "unwind"], ("relaxation", "peaceful")),
        (["backwater", "backwaters", "houseboat", "lagoon", "boat ride", "shikara"], ("backwaters", "peaceful", "nature")),
        (["shop", "shopping", "bazaar", "market", "souvenir", "mall", "textile", "silk"], ("shopping", "culture")),
        (["luxury", "luxurious", "5 star", "five star", "premium", "upscale", "lavish"], ("luxury",)),
        (["modern", "skyline", "futuristic", "cityscape", "tower", "urban"], ("modern",)),
        (["desert", "dunes", "camel", "safari"], ("desert", "adventure")),
        (["honeymoon", "romantic", "anniversary"], ("peaceful", "scenic", "relaxation", "luxury")),
        (["culture", "cultural", "art", "museum", "tradition"], ("culture", "heritage")),
        (["island", "tropical"], ("beach", "scenic")),
    ]

    for phrases, tags in keyword_rules:
        if any(re.search(rf'\b{re.escape(ph.strip())}\b', prompt_lower) for ph in phrases):
            add_tag(*tags)

    if is_intl_prompt:
        add_tag("international")

    # Only add "budget" tag when user explicitly asks for a CHEAP/AFFORDABLE trip
    if any(ph in prompt_lower for ph in ["cheap", "cheapest", "low budget", "ultra budget", "shoestring", "economical", "affordable", "tight budget", "under 2000", "under 1500", "micro"]):
        add_tag("budget")

    if not preferences:
        preferences = ["peaceful", "nature", "food"] if days <= 2 else ["heritage", "nature", "food"]

    budget_tier = classify_budget_tier(budget, traveler_count, days)
    if "luxury" in preferences:
        budget_tier = "LUXURY"
    elif any(w in prompt_lower for w in ["cheap", "ultra budget", "shoestring", "micro"]):
        budget_tier = "MICRO"

    return {
        "origin": origin,
        "destination": destination,
        "traveler_count": traveler_count,
        "budget": budget,
        "currency": "INR",
        "duration": duration,
        "preferences": preferences,
        "trip_type": trip_type,
        "budget_tier": budget_tier
    }
