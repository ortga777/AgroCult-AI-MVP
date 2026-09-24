from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.parcels import router as parcels_router
from app.api.analysis import router as analysis_router
from app.api.producers import router as producers_router
from app.api.production import router as production_router
from app.api.irrigation import router as irrigation_router
from app.api.alerts import router as alerts_router
from app.api.market import router as market_router
from app.api.sales import router as sales_router
from app.api.logistics import router as logistics_router
from app.api.impact import router as impact_router
from app.db import init_db

app = FastAPI(title="AgroCult AI", version="0.9.0", description="Open-data agricultural decision support for Angola.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok", "service": "agrocult-ai", "version": app.version}

app.include_router(parcels_router, prefix="/api/v1")
app.include_router(analysis_router, prefix="/api/v1")
app.include_router(producers_router, prefix="/api/v1")
app.include_router(production_router, prefix="/api/v1")
app.include_router(irrigation_router, prefix="/api/v1")
app.include_router(alerts_router, prefix="/api/v1")
app.include_router(market_router, prefix="/api/v1")
app.include_router(sales_router, prefix="/api/v1")
app.include_router(logistics_router, prefix="/api/v1")
app.include_router(impact_router, prefix="/api/v1")
