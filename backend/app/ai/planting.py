from datetime import date, timedelta

CROP_RULES = {
    "maize": {"min_temp": 18, "max_temp": 32, "rain_min": 2.0, "rain_max": 25.0},
    "beans": {"min_temp": 16, "max_temp": 30, "rain_min": 1.5, "rain_max": 22.0},
    "tomato": {"min_temp": 15, "max_temp": 32, "rain_min": 1.0, "rain_max": 18.0},
    "potato": {"min_temp": 10, "max_temp": 25, "rain_min": 1.0, "rain_max": 16.0},
}

def estimate_planting_windows(points: list[dict], crop: str | None = None) -> list[dict]:
    crops = [crop.lower()] if crop and crop.lower() in CROP_RULES else list(CROP_RULES)
    results = []
    for name in crops:
        rule = CROP_RULES[name]
        candidates = []
        for p in points:
            t = p.get("temperature_mean_c")
            rain = p.get("precipitation_mm")
            if t is None or rain is None:
                continue
            score = 0
            if rule["min_temp"] <= t <= rule["max_temp"]:
                score += 60
            if rule["rain_min"] <= rain <= rule["rain_max"]:
                score += 40
            if score >= 80:
                candidates.append(date.fromisoformat(p["day"]))
        if candidates:
            start = min(candidates)
            end = max(candidates)
            results.append({
                "crop": name,
                "score": min(100, round(len(candidates) / max(1, len(points)) * 100)),
                "window_start": start,
                "window_end": end,
                "method": "historical daily climate rule",
                "note": "Janela indicativa baseada no clima histórico; validar solo, água, variedade e calendário agronómico local.",
            })
        else:
            results.append({
                "crop": name,
                "score": 0,
                "window_start": None,
                "window_end": None,
                "method": "historical daily climate rule",
                "note": "Sem janela indicativa encontrada nos dados consultados.",
            })
    return results
