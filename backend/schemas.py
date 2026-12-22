from pydantic import BaseModel
from typing import Optional


class TripRequest(BaseModel):
    district_name: str
    hour: int
    origin_lat: Optional[float] = None
    origin_lng: Optional[float] = None
    dest_lat: Optional[float] = None
    dest_lng: Optional[float] = None
    user_id: Optional[int] = None


class RiskResponse(BaseModel):
    risk_level: str
    reason: str
    recommendation: str
    district_avg_count: float
    risk_percentile: float
    travel_time: Optional[str] = None
    trip_id: Optional[int] = None