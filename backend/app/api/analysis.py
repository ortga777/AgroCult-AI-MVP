from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.parcel import ParcelModel
from app.ai.climate_engine import analyze_risks, generated_at
from app.ai.suitability import estimate
from app.schemas import Analysis, WeatherPoint
from app.services.open_meteo import forecast

router = APIRouter(prefix="/parcels", tags=["climate-ai"])

def get_parcel(parcel_id: str, db: Session):
    parcel = db.get(ParcelModel, parcel_id)
    if not parcel: raise HTTPException(404, "Parcel not found")
    return parcel

@router.get("/{parcel_id}/weather")
async def parcel_weather(parcel_id: str, db: Session = Depends(get_db)):
    parcel = get_parcel(parcel_id, db); data = await forecast(parcel.latitude, parcel.longitude); hourly = data.get("hourly", {})
    return {"source":"Open-Meteo","timezone":data.get("timezone"),"points":[WeatherPoint(time=t,temperature_c=temp,precipitation_mm=rain,wind_kmh=wind,humidity_pct=humidity,et0_mm=et0).model_dump(mode="json") for t,temp,rain,wind,humidity,et0 in zip(hourly.get("time",[]),hourly.get("temperature_2m",[]),hourly.get("precipitation",[]),hourly.get("wind_speed_10m",[]),hourly.get("relative_humidity_2m",[]),hourly.get("et0_fao_evapotranspiration",[]))]}

@router.get("/{parcel_id}/analysis", response_model=Analysis)
async def parcel_analysis(parcel_id: str, db: Session = Depends(get_db)):
    parcel = get_parcel(parcel_id, db); data = await forecast(parcel.latitude, parcel.longitude)
    return Analysis(parcel_id=parcel.id, source="Open-Meteo + AgroCult transparent rules", generated_at=generated_at(), risks=analyze_risks(data), suitability=estimate(data))

@router.get("/{parcel_id}/risks")
async def parcel_risks(parcel_id: str, db: Session = Depends(get_db)):
    result = await parcel_analysis(parcel_id, db); return {"parcel_id":parcel_id,"risks":result.risks}

@router.get("/{parcel_id}/suitability")
async def parcel_suitability(parcel_id: str, db: Session = Depends(get_db)):
    result = await parcel_analysis(parcel_id, db); return {"parcel_id":parcel_id,"suitability":result.suitability}
