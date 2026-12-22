from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from database import get_db
from models import TripLog
from schemas import TripRequest, RiskResponse
from risk_model import predict_risk

router = APIRouter()


@router.post("/predict-risk", response_model=RiskResponse)
def predict_risk_endpoint(req: TripRequest, db: Session = Depends(get_db)):
    label, reason, recommendation, avg_count, percentile = predict_risk(
        req.district_name, req.hour
    )

    eta = datetime.now() + timedelta(minutes=30)

    trip = TripLog(
        user_id=req.user_id if req.user_id and req.user_id > 0 else None,
        origin_lat=req.origin_lat,
        origin_lng=req.origin_lng,
        dest_lat=req.dest_lat,
        dest_lng=req.dest_lng,
        risk_score=label,
        travel_time=eta,
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)

    return RiskResponse(
        risk_level=label,
        reason=reason,
        recommendation=recommendation,
        district_avg_count=round(float(avg_count), 2),
        risk_percentile=round(float(percentile), 1),
        travel_time=eta.isoformat(),
        trip_id=trip.trip_id,
    )