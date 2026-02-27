"""
Cattle and related data models
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Cattle(Base):
    """Cattle model"""
    __tablename__ = "cattle"
    
    id = Column(Integer, primary_key=True, index=True)
    tag_id = Column(String(50), unique=True, index=True, nullable=False)
    breed = Column(String(100), nullable=False)
    birth_date = Column(DateTime, nullable=False)
    weight = Column(Float, nullable=False)
    gender = Column(String(10), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    health_records = relationship("HealthRecord", back_populates="cattle")
    milk_records = relationship("MilkRecord", back_populates="cattle")
    feed_records = relationship("FeedRecord", back_populates="cattle")
    activity_records = relationship("ActivityRecord", back_populates="cattle")

class HealthRecord(Base):
    """Health record model"""
    __tablename__ = "health_records"
    
    id = Column(Integer, primary_key=True, index=True)
    cattle_id = Column(Integer, ForeignKey("cattle.id"), nullable=False)
    record_date = Column(DateTime, nullable=False)
    body_temperature = Column(Float)
    heart_rate = Column(Integer)
    vaccination_status = Column(String(100))
    disease_diagnosed = Column(String(200))
    treatment_given = Column(Text)
    veterinarian_notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    cattle = relationship("Cattle", back_populates="health_records")

class MilkRecord(Base):
    """Milk production record model"""
    __tablename__ = "milk_records"
    
    id = Column(Integer, primary_key=True, index=True)
    cattle_id = Column(Integer, ForeignKey("cattle.id"), nullable=False)
    record_date = Column(DateTime, nullable=False)
    morning_yield = Column(Float, nullable=False)
    evening_yield = Column(Float, nullable=False)
    total_daily_yield = Column(Float, nullable=False)
    lactation_stage = Column(String(50))
    parity = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    cattle = relationship("Cattle", back_populates="milk_records")

class FeedRecord(Base):
    """Feed and nutrition record model"""
    __tablename__ = "feed_records"
    
    id = Column(Integer, primary_key=True, index=True)
    cattle_id = Column(Integer, ForeignKey("cattle.id"), nullable=False)
    record_date = Column(DateTime, nullable=False)
    feed_type = Column(String(100), nullable=False)
    quantity_kg = Column(Float, nullable=False)
    feeding_time = Column(String(50))
    supplements = Column(String(200))
    water_intake_liters = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    cattle = relationship("Cattle", back_populates="feed_records")

class ActivityRecord(Base):
    """Activity and behavior record model"""
    __tablename__ = "activity_records"
    
    id = Column(Integer, primary_key=True, index=True)
    cattle_id = Column(Integer, ForeignKey("cattle.id"), nullable=False)
    record_date = Column(DateTime, nullable=False)
    walking_distance_km = Column(Float)
    grazing_duration_hours = Column(Float)
    rumination_time_hours = Column(Float)
    resting_time_hours = Column(Float)
    activity_level = Column(String(50))  # low, medium, high
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    cattle = relationship("Cattle", back_populates="activity_records")

class EnvironmentRecord(Base):
    """Environment conditions record model"""
    __tablename__ = "environment_records"
    
    id = Column(Integer, primary_key=True, index=True)
    record_date = Column(DateTime, nullable=False)
    temperature_celsius = Column(Float, nullable=False)
    humidity_percentage = Column(Float, nullable=False)
    season = Column(String(50), nullable=False)
    ventilation_quality = Column(String(50))  # poor, fair, good, excellent
    cleanliness_score = Column(Integer)  # 1-10 scale
    weather_conditions = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
