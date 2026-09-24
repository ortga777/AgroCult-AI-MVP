def water_balance_percent(available_liters_day: float | None, required_liters_day: float | None) -> float | None:
    if available_liters_day is None or required_liters_day is None or required_liters_day <= 0:
        return None
    return round((available_liters_day / required_liters_day) * 100, 2)

def water_status(available_liters_day: float | None, required_liters_day: float | None) -> str:
    balance = water_balance_percent(available_liters_day, required_liters_day)
    if balance is None:
        return "unknown"
    if balance < 70:
        return "critical"
    if balance < 100:
        return "attention"
    return "adequate"
