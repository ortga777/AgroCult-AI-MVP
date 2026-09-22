from app.schemas import Suitability

CROPS = {
    "maize": {"min_temp": 18, "max_temp": 34, "rain_min": 250},
    "beans": {"min_temp": 16, "max_temp": 30, "rain_min": 200},
    "tomato": {"min_temp": 15, "max_temp": 32, "rain_min": 180},
    "potato": {"min_temp": 10, "max_temp": 25, "rain_min": 150},
}

def classify(score: int) -> str:
    if score >= 80: return "Favorable"
    if score >= 60: return "Moderate"
    return "Limited"

def estimate(weather: dict) -> list[Suitability]:
    h = weather.get("hourly", {})
    temps = [x for x in h.get("temperature_2m", []) if x is not None]
    rain = [x or 0 for x in h.get("precipitation", [])]
    if not temps:
        return []
    mean_temp = sum(temps) / len(temps)
    total_rain = sum(rain)
    results = []
    for crop, rule in CROPS.items():
        score = 50
        factors = []
        if rule["min_temp"] <= mean_temp <= rule["max_temp"]:
            score += 30
            factors.append("temperature within heuristic range")
        else:
            score -= 15
            factors.append("temperature outside heuristic range")
        if total_rain >= rule["rain_min"]:
            score += 20
            factors.append("forecast precipitation meets heuristic threshold")
        else:
            factors.append("forecast precipitation below heuristic threshold")
        score = max(0, min(100, score))
        results.append(Suitability(crop=crop, score=score, class_name=classify(score), factors=factors))
    return results
