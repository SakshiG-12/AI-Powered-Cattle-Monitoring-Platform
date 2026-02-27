"""
Cattle management API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.cattle import Cattle, MilkRecord, HealthRecord, FeedRecord, ActivityRecord, EnvironmentRecord

router = APIRouter()

@router.get("/")
async def get_all_cattle(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """
    Get list of all cattle with optional filtering
    """
    try:
        query = db.query(Cattle)
        if active_only:
            query = query.filter(Cattle.is_active == True)
        
        cattle_list = query.offset(skip).limit(limit).all()
        
        result = []
        for cattle in cattle_list:
            # Get latest milk yield
            latest_milk = db.query(MilkRecord).filter(
                MilkRecord.cattle_id == cattle.id
            ).order_by(MilkRecord.record_date.desc()).first()
            
            # Get latest health record
            latest_health = db.query(HealthRecord).filter(
                HealthRecord.cattle_id == cattle.id
            ).order_by(HealthRecord.record_date.desc()).first()
            
            result.append({
                "id": cattle.id,
                "tag_id": cattle.tag_id,
                "breed": cattle.breed,
                "birth_date": cattle.birth_date.isoformat(),
                "weight": cattle.weight,
                "gender": cattle.gender,
                "is_active": cattle.is_active,
                "latest_milk_yield": latest_milk.total_daily_yield if latest_milk else None,
                "latest_health_status": latest_health.disease_diagnosed if latest_health else "Healthy",
                "created_at": cattle.created_at.isoformat()
            })
        
        return {
            "cattle": result,
            "total": len(result),
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch cattle: {str(e)}")

@router.get("/{cattle_id}")
async def get_cattle_details(
    cattle_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific cattle
    """
    try:
        cattle = db.query(Cattle).filter(Cattle.id == cattle_id).first()
        if not cattle:
            raise HTTPException(status_code=404, detail="Cattle not found")
        
        # Get recent records
        milk_records = db.query(MilkRecord).filter(
            MilkRecord.cattle_id == cattle_id
        ).order_by(MilkRecord.record_date.desc()).limit(30).all()
        
        health_records = db.query(HealthRecord).filter(
            HealthRecord.cattle_id == cattle_id
        ).order_by(HealthRecord.record_date.desc()).limit(10).all()
        
        feed_records = db.query(FeedRecord).filter(
            FeedRecord.cattle_id == cattle_id
        ).order_by(FeedRecord.record_date.desc()).limit(7).all()
        
        activity_records = db.query(ActivityRecord).filter(
            ActivityRecord.cattle_id == cattle_id
        ).order_by(ActivityRecord.record_date.desc()).limit(7).all()
        
        # Calculate statistics
        total_milk_yield = sum(record.total_daily_yield for record in milk_records)
        avg_milk_yield = total_milk_yield / len(milk_records) if milk_records else 0
        
        # Calculate age
        age_days = (datetime.now() - cattle.birth_date).days
        age_years = age_days / 365.25
        
        return {
            "cattle": {
                "id": cattle.id,
                "tag_id": cattle.tag_id,
                "breed": cattle.breed,
                "birth_date": cattle.birth_date.isoformat(),
                "age_days": age_days,
                "age_years": round(age_years, 2),
                "weight": cattle.weight,
                "gender": cattle.gender,
                "is_active": cattle.is_active,
                "created_at": cattle.created_at.isoformat()
            },
            "statistics": {
                "total_milk_yield_30_days": total_milk_yield,
                "average_daily_yield": round(avg_milk_yield, 2),
                "records_count": {
                    "milk": len(milk_records),
                    "health": len(health_records),
                    "feed": len(feed_records),
                    "activity": len(activity_records)
                }
            },
            "recent_records": {
                "milk": [
                    {
                        "date": record.record_date.isoformat(),
                        "morning_yield": record.morning_yield,
                        "evening_yield": record.evening_yield,
                        "total_yield": record.total_daily_yield,
                        "lactation_stage": record.lactation_stage
                    } for record in milk_records[:10]
                ],
                "health": [
                    {
                        "date": record.record_date.isoformat(),
                        "body_temperature": record.body_temperature,
                        "heart_rate": record.heart_rate,
                        "disease_diagnosed": record.disease_diagnosed,
                        "treatment_given": record.treatment_given
                    } for record in health_records[:5]
                ],
                "feed": [
                    {
                        "date": record.record_date.isoformat(),
                        "feed_type": record.feed_type,
                        "quantity_kg": record.quantity_kg,
                        "water_intake_liters": record.water_intake_liters
                    } for record in feed_records[:5]
                ],
                "activity": [
                    {
                        "date": record.record_date.isoformat(),
                        "walking_distance_km": record.walking_distance_km,
                        "grazing_duration_hours": record.grazing_duration_hours,
                        "rumination_time_hours": record.rumination_time_hours,
                        "activity_level": record.activity_level
                    } for record in activity_records[:5]
                ]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch cattle details: {str(e)}")

@router.get("/{cattle_id}/milk-history")
async def get_milk_history(
    cattle_id: int,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get milk production history for a specific cattle
    """
    try:
        cattle = db.query(Cattle).filter(Cattle.id == cattle_id).first()
        if not cattle:
            raise HTTPException(status_code=404, detail="Cattle not found")
        
        # Get milk records for specified period
        start_date = datetime.now() - timedelta(days=days)
        milk_records = db.query(MilkRecord).filter(
            MilkRecord.cattle_id == cattle_id,
            MilkRecord.record_date >= start_date
        ).order_by(MilkRecord.record_date.desc()).all()
        
        result = []
        for record in milk_records:
            result.append({
                "date": record.record_date.isoformat(),
                "morning_yield": record.morning_yield,
                "evening_yield": record.evening_yield,
                "total_yield": record.total_daily_yield,
                "lactation_stage": record.lactation_stage,
                "parity": record.parity
            })
        
        return {
            "cattle_id": cattle_id,
            "cattle_tag": cattle.tag_id,
            "period_days": days,
            "records": result,
            "total_records": len(result)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch milk history: {str(e)}")

@router.get("/{cattle_id}/health-history")
async def get_health_history(
    cattle_id: int,
    days: int = 90,
    db: Session = Depends(get_db)
):
    """
    Get health history for a specific cattle
    """
    try:
        cattle = db.query(Cattle).filter(Cattle.id == cattle_id).first()
        if not cattle:
            raise HTTPException(status_code=404, detail="Cattle not found")
        
        # Get health records for specified period
        start_date = datetime.now() - timedelta(days=days)
        health_records = db.query(HealthRecord).filter(
            HealthRecord.cattle_id == cattle_id,
            HealthRecord.record_date >= start_date
        ).order_by(HealthRecord.record_date.desc()).all()
        
        result = []
        for record in health_records:
            result.append({
                "date": record.record_date.isoformat(),
                "body_temperature": record.body_temperature,
                "heart_rate": record.heart_rate,
                "vaccination_status": record.vaccination_status,
                "disease_diagnosed": record.disease_diagnosed,
                "treatment_given": record.treatment_given,
                "veterinarian_notes": record.veterinarian_notes
            })
        
        return {
            "cattle_id": cattle_id,
            "cattle_tag": cattle.tag_id,
            "period_days": days,
            "records": result,
            "total_records": len(result)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch health history: {str(e)}")

@router.get("/dashboard/summary")
async def get_dashboard_summary(
    db: Session = Depends(get_db)
):
    """
    Get dashboard summary statistics
    """
    try:
        # Get total cattle count
        total_cattle = db.query(Cattle).count()
        active_cattle = db.query(Cattle).filter(Cattle.is_active == True).count()
        
        # Get recent milk production (last 7 days)
        start_date = datetime.now() - timedelta(days=7)
        recent_milk = db.query(MilkRecord).filter(
            MilkRecord.record_date >= start_date
        ).all()
        
        total_milk_7_days = sum(record.total_daily_yield for record in recent_milk)
        avg_daily_milk = total_milk_7_days / 7 if recent_milk else 0
        
        # Get health alerts (recent disease diagnoses)
        recent_health = db.query(HealthRecord).filter(
            HealthRecord.record_date >= start_date,
            HealthRecord.disease_diagnosed != None,
            HealthRecord.disease_diagnosed != ""
        ).count()
        
        # Get breeds distribution
        breeds = db.query(Cattle.breed, func.count(Cattle.id)).group_by(
            Cattle.breed
        ).all()
        
        return {
            "cattle_summary": {
                "total_cattle": total_cattle,
                "active_cattle": active_cattle,
                "inactive_cattle": total_cattle - active_cattle
            },
            "milk_production": {
                "total_milk_7_days": round(total_milk_7_days, 2),
                "average_daily_milk": round(avg_daily_milk, 2),
                "total_records_7_days": len(recent_milk)
            },
            "health_alerts": {
                "disease_cases_7_days": recent_health,
                "alert_level": "High" if recent_health > 5 else "Medium" if recent_health > 2 else "Low"
            },
            "breeds_distribution": [
                {"breed": breed, "count": count} for breed, count in breeds
            ],
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch dashboard summary: {str(e)}")
