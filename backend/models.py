from sqlalchemy import Column, Integer, String, DECIMAL, TIMESTAMP, ForeignKey, Text
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    phone_number = Column(String(15), unique=True, nullable=False)
    secret_pin = Column(String(4), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())


class EmergencyContact(Base):
    __tablename__ = "emergency_contacts"
    contact_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"))
    contact_name = Column(String(100))
    contact_phone = Column(String(15), nullable=False)


class CrimeRecord(Base):
    __tablename__ = "crime_records"
    record_id = Column(Integer, primary_key=True, index=True)
    district_name = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    hour = Column(Integer)
    incident_count = Column(Integer, default=1)


class CrowdsourcedReport(Base):
    __tablename__ = "crowdsourced_reports"
    report_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="SET NULL"))
    latitude = Column(DECIMAL(9, 6), nullable=False)
    longitude = Column(DECIMAL(9, 6), nullable=False)
    category = Column(String(50), nullable=False)
    description = Column(Text)
    reported_at = Column(TIMESTAMP, server_default=func.now())


class TripLog(Base):
    __tablename__ = "trip_logs"
    trip_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"))
    origin_lat = Column(DECIMAL(9, 6))
    origin_lng = Column(DECIMAL(9, 6))
    dest_lat = Column(DECIMAL(9, 6))
    dest_lng = Column(DECIMAL(9, 6))
    risk_score = Column(String(20))
    travel_time = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, server_default=func.now())
    