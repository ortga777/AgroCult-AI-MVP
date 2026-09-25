from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.market import BuyerModel, MarketDemandModel
from app.models.offer import OfferModel
from app.models.production import ProductionCycleModel
from app.models.organization import UserModel
from app.schemas import Buyer, BuyerCreate, MarketDemand, MarketDemandCreate, MarketOffer, MarketOfferCreate, MarketOfferStatusUpdate
from app.services.auth import get_current_user

router=APIRouter(prefix="/market",tags=["market"])
def buyer_schema(x): return Buyer(id=x.id,name=x.name,phone=x.phone,province=x.province,municipality=x.municipality,buyer_type=x.buyer_type,created_at=x.created_at)
def demand_schema(x): return MarketDemand(id=x.id,buyer_id=x.buyer_id,crop=x.crop,quantity_kg=x.quantity_kg,target_price_per_kg=x.target_price_per_kg,delivery_location=x.delivery_location,status=x.status,notes=x.notes,created_at=x.created_at)
def offer_schema(x): return MarketOffer(id=x.id,demand_id=x.demand_id,production_id=x.production_id,quantity_kg=x.quantity_kg,price_per_kg=x.price_per_kg,status=x.status,note=x.note,created_at=x.created_at,updated_at=x.updated_at)

@router.get("/buyers",response_model=list[Buyer])
def list_buyers(db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    return [buyer_schema(x) for x in db.query(BuyerModel).filter(BuyerModel.organization_id==user.organization_id).order_by(BuyerModel.created_at.desc()).all()]

@router.post("/buyers",response_model=Buyer,status_code=201)
def create_buyer(payload:BuyerCreate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    x=BuyerModel(id=f"BY-{uuid4().hex[:8].upper()}",organization_id=user.organization_id,**payload.model_dump());db.add(x);db.commit();db.refresh(x);return buyer_schema(x)

@router.get("/demands",response_model=list[MarketDemand])
def list_demands(crop:str|None=None,status:str|None=None,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    q=db.query(MarketDemandModel).filter(MarketDemandModel.organization_id==user.organization_id)
    if crop:q=q.filter(MarketDemandModel.crop==crop)
    if status:q=q.filter(MarketDemandModel.status==status)
    return [demand_schema(x) for x in q.order_by(MarketDemandModel.created_at.desc()).all()]

@router.post("/demands",response_model=MarketDemand,status_code=201)
def create_demand(payload:MarketDemandCreate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    if not db.query(BuyerModel).filter(BuyerModel.id==payload.buyer_id,BuyerModel.organization_id==user.organization_id).first():raise HTTPException(404,"Buyer not found")
    if payload.status not in {"open","matched","closed"}:raise HTTPException(400,"Invalid demand status")
    x=MarketDemandModel(id=f"DM-{uuid4().hex[:8].upper()}",organization_id=user.organization_id,**payload.model_dump());db.add(x);db.commit();db.refresh(x);return demand_schema(x)

@router.get("/matches",response_model=list[dict])
def list_matches(crop:str|None=None,min_quantity_kg:float=0,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    q=db.query(ProductionCycleModel).filter(ProductionCycleModel.organization_id==user.organization_id,ProductionCycleModel.status.in_({"harvested","closed"}),ProductionCycleModel.actual_quantity_kg.isnot(None))
    if crop:q=q.filter(ProductionCycleModel.crop==crop)
    productions=q.all()
    dq=db.query(MarketDemandModel).filter(MarketDemandModel.organization_id==user.organization_id,MarketDemandModel.status=="open")
    if crop:dq=dq.filter(MarketDemandModel.crop==crop)
    matches=[]
    for p in productions:
        available=max((p.actual_quantity_kg or 0)-(p.losses_kg or 0),0)
        if available<min_quantity_kg:continue
        for d in dq.all():
            if d.crop.strip().lower()!=p.crop.strip().lower() or d.quantity_kg<=0:continue
            matches.append({"production_id":p.id,"buyer_id":d.buyer_id,"demand_id":d.id,"crop":p.crop,"available_quantity_kg":round(available,2),"demand_quantity_kg":round(d.quantity_kg,2),"match_quantity_kg":round(min(available,d.quantity_kg),2),"target_price_per_kg":d.target_price_per_kg,"delivery_location":d.delivery_location,"match_reason":"crop_match"})
    return matches

@router.get("/offers",response_model=list[MarketOffer])
def list_offers(demand_id:str|None=None,production_id:str|None=None,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    q=db.query(OfferModel).filter(OfferModel.organization_id==user.organization_id)
    if demand_id:q=q.filter(OfferModel.demand_id==demand_id)
    if production_id:q=q.filter(OfferModel.production_id==production_id)
    return [offer_schema(x) for x in q.order_by(OfferModel.created_at.desc()).all()]

@router.post("/offers",response_model=MarketOffer,status_code=201)
def create_offer(payload:MarketOfferCreate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    demand=db.query(MarketDemandModel).filter(MarketDemandModel.id==payload.demand_id,MarketDemandModel.organization_id==user.organization_id).first()
    production=db.query(ProductionCycleModel).filter(ProductionCycleModel.id==payload.production_id,ProductionCycleModel.organization_id==user.organization_id).first()
    if not demand:raise HTTPException(404,"Demand not found")
    if not production:raise HTTPException(404,"Production not found")
    if demand.status!="open":raise HTTPException(400,"Demand is not open")
    if production.status not in {"harvested","closed"}:raise HTTPException(400,"Production is not ready for market offer")
    available=max((production.actual_quantity_kg or 0)-(production.losses_kg or 0),0)
    if payload.quantity_kg>available:raise HTTPException(400,"Offer quantity exceeds available production")
    if demand.crop.strip().lower()!=production.crop.strip().lower():raise HTTPException(400,"Crop does not match demand")
    if payload.status not in {"pending","accepted","rejected","countered"}:raise HTTPException(400,"Invalid offer status")
    x=OfferModel(id=f"OF-{uuid4().hex[:8].upper()}",organization_id=user.organization_id,**payload.model_dump());db.add(x);db.commit();db.refresh(x);return offer_schema(x)

@router.patch("/offers/{offer_id}/status",response_model=MarketOffer)
def update_offer_status(offer_id:str,payload:MarketOfferStatusUpdate,db:Session=Depends(get_db),user:UserModel=Depends(get_current_user)):
    x=db.query(OfferModel).filter(OfferModel.id==offer_id,OfferModel.organization_id==user.organization_id).first()
    if not x:raise HTTPException(404,"Offer not found")
    if payload.status not in {"pending","accepted","rejected","countered"}:raise HTTPException(400,"Invalid offer status")
    x.status=payload.status
    if payload.status=="accepted":
        demand=db.query(MarketDemandModel).filter(MarketDemandModel.id==x.demand_id,MarketDemandModel.organization_id==user.organization_id).first()
        if demand:demand.status="matched"
    db.commit();db.refresh(x);return offer_schema(x)
