def productivity_kg_per_hectare(quantity_kg: float | None, area_hectares: float) -> float | None:
    if quantity_kg is None or area_hectares <= 0:
        return None
    return round(quantity_kg / area_hectares, 2)

def loss_rate_percent(actual_quantity_kg: float | None, losses_kg: float | None) -> float | None:
    actual = actual_quantity_kg or 0
    losses = losses_kg or 0
    total = actual + losses
    if total <= 0:
        return None
    return round((losses / total) * 100, 2)
