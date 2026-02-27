"""
Prediction API endpoints for milk yield and disease detection
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta
import pandas as pd

from app.core.database import get_db
from app.models.cattle import Cattle, MilkRecord, HealthRecord, FeedRecord, ActivityRecord, EnvironmentRecord
from app.ml.yield_predictor import YieldPredictor
from app.ml.disease_detector import DiseaseDetector

router = APIRouter()

@router.post("/yield/{cattle_id}")
async def predict_milk_yield(
    cattle_id: int,
    days_ahead: int = 7,
    db: Session = Depends(get_db)
):
    """
    Predict milk yield for a specific cattle for the next N days
    """
    try:
        # Get cattle data
        cattle = db.query(Cattle).filter(Cattle.id == cattle_id).first()
        if not cattle:
            raise HTTPException(status_code=404, detail="Cattle not found")
        
        # Get historical data for the cattle
        milk_data = db.query(MilkRecord).filter(
            MilkRecord.cattle_id == cattle_id
        ).order_by(MilkRecord.record_date.desc()).limit(30).all()
        
        feed_data = db.query(FeedRecord).filter(
            FeedRecord.cattle_id == cattle_id
        ).order_by(FeedRecord.record_date.desc()).limit(30).all()
        
        activity_data = db.query(ActivityRecord).filter(
            ActivityRecord.cattle_id == cattle_id
        ).order_by(ActivityRecord.record_date.desc()).limit(30).all()
        
        # Get latest environment data
        env_data = db.query(EnvironmentRecord).order_by(
            EnvironmentRecord.record_date.desc()
        ).first()
        
        if not milk_data:
            raise HTTPException(status_code=400, detail="Insufficient historical data for prediction")
        
        # Prepare data for prediction
        predictor = YieldPredictor()
        predictions = predictor.predict_yield(
            cattle_data=cattle,
            milk_history=milk_data,
            feed_history=feed_data,
            activity_history=activity_data,
            environment_data=env_data,
            days_ahead=days_ahead
        )
        
        return {
            "cattle_id": cattle_id,
            "cattle_tag": cattle.tag_id,
            "predictions": predictions,
            "prediction_date": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.post("/disease/{cattle_id}")
async def predict_disease_risk(
    cattle_id: int,
    db: Session = Depends(get_db)
):
    """
    Predict disease risk for a specific cattle
    """
    try:
        # Get cattle data
        cattle = db.query(Cattle).filter(Cattle.id == cattle_id).first()
        if not cattle:
            raise HTTPException(status_code=404, detail="Cattle not found")
        
        # Get recent health and production data
        health_data = db.query(HealthRecord).filter(
            HealthRecord.cattle_id == cattle_id
        ).order_by(HealthRecord.record_date.desc()).limit(10).all()
        
        milk_data = db.query(MilkRecord).filter(
            MilkRecord.cattle_id == cattle_id
        ).order_by(MilkRecord.record_date.desc()).limit(14).all()
        
        feed_data = db.query(FeedRecord).filter(
            FeedRecord.cattle_id == cattle_id
        ).order_by(FeedRecord.record_date.desc()).limit(7).all()
        
        activity_data = db.query(ActivityRecord).filter(
            ActivityRecord.cattle_id == cattle_id
        ).order_by(ActivityRecord.record_date.desc()).limit(7).all()
        
        if not milk_data:
            raise HTTPException(status_code=400, detail="Insufficient data for disease prediction")
        
        # Predict disease risk
        detector = DiseaseDetector()
        disease_risks = detector.predict_disease_risk(
            cattle_data=cattle,
            health_history=health_data,
            milk_history=milk_data,
            feed_history=feed_data,
            activity_history=activity_data
        )
        
        return {
            "cattle_id": cattle_id,
            "cattle_tag": cattle.tag_id,
            "disease_risks": disease_risks,
            "prediction_date": datetime.now().isoformat(),
            "recommendations": detector.get_recommendations(disease_risks)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Disease prediction failed: {str(e)}")

@router.get("/yield/bulk")
async def predict_bulk_yield(
    days_ahead: int = 7,
    db: Session = Depends(get_db)
):
    """
    Predict milk yield for all active cattle
    """
    try:
        # Get all active cattle
        cattle_list = db.query(Cattle).filter(Cattle.is_active == True).all()
        
        if not cattle_list:
            raise HTTPException(status_code=404, detail="No active cattle found")
        
        predictions = []
        predictor = YieldPredictor()
        
        for cattle in cattle_list:
            try:
                # Get recent data for each cattle
                milk_data = db.query(MilkRecord).filter(
                    MilkRecord.cattle_id == cattle.id
                ).order_by(MilkRecord.record_date.desc()).limit(30).all()
                
                if milk_data:
                    feed_data = db.query(FeedRecord).filter(
                        FeedRecord.cattle_id == cattle.id
                    ).order_by(FeedRecord.record_date.desc()).limit(30).all()
                    
                    activity_data = db.query(ActivityRecord).filter(
                        ActivityRecord.cattle_id == cattle.id
                    ).order_by(ActivityRecord.record_date.desc()).limit(30).all()
                    
                    env_data = db.query(EnvironmentRecord).order_by(
                        EnvironmentRecord.record_date.desc()
                    ).first()
                    
                    cattle_predictions = predictor.predict_yield(
                        cattle_data=cattle,
                        milk_history=milk_data,
                        feed_history=feed_data,
                        activity_history=activity_data,
                        environment_data=env_data,
                        days_ahead=days_ahead
                    )
                    
                    predictions.append({
                        "cattle_id": cattle.id,
                        "cattle_tag": cattle.tag_id,
                        "predictions": cattle_predictions
                    })
                    
            except Exception as e:
                # Skip cattle with insufficient data
                continue
        
        return {
            "predictions": predictions,
            "total_cattle": len(cattle_list),
            "successful_predictions": len(predictions),
            "prediction_date": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk prediction failed: {str(e)}")

@router.get("/disease/bulk")
async def predict_bulk_disease_risk(
    db: Session = Depends(get_db)
):
    """
    Predict disease risk for all active cattle
    """
    try:
        # Get all active cattle
        cattle_list = db.query(Cattle).filter(Cattle.is_active == True).all()
        
        if not cattle_list:
            raise HTTPException(status_code=404, detail="No active cattle found")
        
        disease_predictions = []
        detector = DiseaseDetector()
        
        for cattle in cattle_list:
            try:
                # Get recent data for each cattle
                health_data = db.query(HealthRecord).filter(
                    HealthRecord.cattle_id == cattle.id
                ).order_by(HealthRecord.record_date.desc()).limit(10).all()
                
                milk_data = db.query(MilkRecord).filter(
                    MilkRecord.cattle_id == cattle.id
                ).order_by(MilkRecord.record_date.desc()).limit(14).all()
                
                if milk_data:
                    feed_data = db.query(FeedRecord).filter(
                        FeedRecord.cattle_id == cattle.id
                    ).order_by(FeedRecord.record_date.desc()).limit(7).all()
                    
                    activity_data = db.query(ActivityRecord).filter(
                        ActivityRecord.cattle_id == cattle.id
                    ).order_by(ActivityRecord.record_date.desc()).limit(7).all()
                    
                    disease_risks = detector.predict_disease_risk(
                        cattle_data=cattle,
                        health_history=health_data,
                        milk_history=milk_data,
                        feed_history=feed_data,
                        activity_history=activity_data
                    )
                    
                    disease_predictions.append({
                        "cattle_id": cattle.id,
                        "cattle_tag": cattle.tag_id,
                        "disease_risks": disease_risks,
                        "recommendations": detector.get_recommendations(disease_risks)
                    })
                    
            except Exception as e:
                # Skip cattle with insufficient data
                continue
        
        return {
            "disease_predictions": disease_predictions,
            "total_cattle": len(cattle_list),
            "successful_predictions": len(disease_predictions),
            "prediction_date": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk disease prediction failed: {str(e)}")
