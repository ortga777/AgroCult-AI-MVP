from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.db import get_db
from app.models.organization import UserModel
from app.models.parcel import ParcelModel
from app.models.climate import ClimateDailyModel
from app.ai.climate_engine import analyze_risks, generated_at
from app.ai.suitability import estimate
from app.ai.planting import estimate_planting_windows
from app.schemas import Analysis, ClimateDaily, PlantingWindow, WeatherPoint
from app.services.open_meteo import forecast
from app.services.historical_climate import fetch_history
from app.services.alert_engine import sync_climate_alerts

router = APIRouter(prefix="/parcels", tags=["climate-ai"])


def get_parcel(parcel_id: str, organization_id: str, db: Session):
    parcel = (
        db.query(ParcelModel)
        .filter(ParcelModel.id == parcel_id, ParcelModel.organization_id == organization_id)
        .first()
    )
    if not parcel:
        raise HTTPException(404, "Parcel not found")
    return parcel


@router.get("/{parcel_id}/weather")
async def parcel_weather(parcel_id: str, db: Session = Depends(get_db),
                         user: UserModel = Depends(get_current_user)):
    parcel = get_parcel(parcel_id, user.organization_id, db)
    data = await forecast(parcel.latitude, parcel.longitude)
    hourly = data.get("hourly", {})
    return {"source": "Open-Meteo", "timezone": data.get("timezone"), "points": [
        WeatherPoint(time=t, temperature_c=temp, precipitation_mm=rain, wind_kmh=wind,
                     humidity_pct=humidity, et0_mm=et0).model_dump(mode="json")
        for t, temp, rain, wind, humidity, et0 in zip(
            hourly.get("time", []), hourly.get("temperature_2m", []),
            hourly.get("precipitation", []), hourly.get("wind_speed_10m", []),
            hourly.get("relative_humidity_2m", []), hourly.get("et0_fao_evapotranspiration", []))
    ]}


@router.get("/{parcel_id}/analysis", response_model=Analysis)
async def parcel_analysis(parcel_id: str, db: Session = Depends(get_db),
                           user: UserModel = Depends(get_current_user)):
    parcel = get_parcel(parcel_id, user.organization_id, db)
    data = await forecast(parcel.latitude, parcel.longitude)
    sync_climate_alerts(db, parcel.id, data, parcel.organization_id)
    return Analysis(parcel_id=parcel.id, source="Open-Meteo + AgroCult transparent rules",
                    generated_at=generated_at(), risks=analyze_risks(data), suitability=estimate(data))


@router.get("/{parcel_id}/climate/history", response_model=list[ClimateDaily])
async def parcel_climate_history(parcel_id: str, days: int = Query(default=365, ge=30, le=3650),
                                 db: Session = Depends(get_db),
                                 user: UserModel = Depends(get_current_user)):
    parcel = get_parcel(parcel_id, user.organization_id, db)
    data = await fetch_history(parcel.latitude, parcel.longitude, days)
    daily = data.get("daily", {})
    rows = []
    for values in zip(daily.get("time", []), daily.get("temperature_2m_min", []), daily.get("temperature_2m_mean", []),
                      daily.get("temperature_2m_max", []), daily.get("precipitation_sum", []),
                      daily.get("et0_fao_evapotranspiration", [])):
        day, tmin, tmean, tmax, rain, et0 = values
        rows.append({"day": day, "temperature_min_c": tmin, "temperature_mean_c": tmean,
                     "temperature_max_c": tmax, "precipitation_mm": rain, "et0_mm": et0})
    for row in rows:
        day = date.fromisoformat(row["day"])
        existing = db.query(ClimateDailyModel).filter(
            ClimateDailyModel.parcel_id == parcel.id, ClimateDailyModel.day == day).one_or_none()
        if existing:
            for key, value in row.items():
                if key != "day": setattr(existing, key, value)
            existing.source = "Open-Meteo Historical Weather API"
        else:
            db.add(ClimateDailyModel(parcel_id=parcel.id, day=day,
                                     temperature_min_c=row["temperature_min_c"],
                                     temperature_mean_c=row["temperature_mean_c"],
                                     temperature_max_c=row["temperature_max_c"],
                                     precipitation_mm=row["precipitation_mm"], et0_mm=row["et0_mm"],
                                     source="Open-Meteo Historical Weather API"))
    db.commit()
    return [ClimateDaily(**row) for row in rows]


@router.get("/{parcel_id}/planting-window", response_model=list[PlantingWindow])
async def parcel_planting_window(parcel_id: str, crop: str | None = Query(default=None),
                                  days: int = Query(default=365, ge=30, le=3650),
                                  db: Session = Depends(get_db),
                                  user: UserModel = Depends(get_current_user)):
    history = await parcel_climate_history(parcel_id, days, db, user)
    points = [item.model_dump(mode="json") for item in history]
    return estimate_planting_windows(points, crop)


@router.get("/{parcel_id}/risks")
async def parcel_risks(parcel_id: str, db: Session = Depends(get_db),
                        user: UserModel = Depends(get_current_user)):
    result = await parcel_analysis(parcel_id, db, user)
    return {"parcel_id": parcel_id, "risks": result.risks}


@router.get("/{parcel_id}/suitability")
async def parcel_suitability(parcel_id: str, db: Session = Depends(get_db),
                             user: UserModel = Depends(get_current_user)):
    result = await parcel_analysis(parcel_id, db, user)
    return {"parcel_id": parcel_id, "suitability": result.suitability}
