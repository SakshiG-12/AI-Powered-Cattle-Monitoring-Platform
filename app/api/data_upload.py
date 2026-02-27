"""
Data upload API endpoints
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
import io
from datetime import datetime

from app.core.database import get_db
from app.models.cattle import Cattle, MilkRecord, HealthRecord, FeedRecord, ActivityRecord, EnvironmentRecord

router = APIRouter()

@router.post("/upload/cattle")
async def upload_cattle_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload cattle master data from CSV/Excel file
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type and read accordingly
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Validate required columns
        required_columns = ['tag_id', 'breed', 'birth_date', 'weight', 'gender']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_columns}"
            )
        
        # Process and save data
        saved_count = 0
        for _, row in df.iterrows():
            # Check if cattle already exists
            existing_cattle = db.query(Cattle).filter(
                Cattle.tag_id == row['tag_id']
            ).first()
            
            if not existing_cattle:
                cattle = Cattle(
                    tag_id=row['tag_id'],
                    breed=row['breed'],
                    birth_date=pd.to_datetime(row['birth_date']),
                    weight=float(row['weight']),
                    gender=row['gender']
                )
                db.add(cattle)
                saved_count += 1
        
        db.commit()
        
        return {
            "message": f"Successfully uploaded {saved_count} cattle records",
            "total_records": len(df),
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/upload/milk")
async def upload_milk_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload milk production data from CSV/Excel file
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type and read accordingly
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Validate required columns
        required_columns = ['tag_id', 'record_date', 'morning_yield', 'evening_yield']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_columns}"
            )
        
        # Process and save data
        saved_count = 0
        for _, row in df.iterrows():
            # Find cattle by tag_id
            cattle = db.query(Cattle).filter(Cattle.tag_id == row['tag_id']).first()
            if not cattle:
                continue  # Skip if cattle not found
            
            milk_record = MilkRecord(
                cattle_id=cattle.id,
                record_date=pd.to_datetime(row['record_date']),
                morning_yield=float(row['morning_yield']),
                evening_yield=float(row['evening_yield']),
                total_daily_yield=float(row['morning_yield']) + float(row['evening_yield']),
                lactation_stage=row.get('lactation_stage', ''),
                parity=int(row.get('parity', 1))
            )
            db.add(milk_record)
            saved_count += 1
        
        db.commit()
        
        return {
            "message": f"Successfully uploaded {saved_count} milk records",
            "total_records": len(df),
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/upload/feed")
async def upload_feed_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload feed and nutrition data from CSV/Excel file
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type and read accordingly
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Validate required columns
        required_columns = ['tag_id', 'record_date', 'feed_type', 'quantity_kg']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_columns}"
            )
        
        # Process and save data
        saved_count = 0
        for _, row in df.iterrows():
            # Find cattle by tag_id
            cattle = db.query(Cattle).filter(Cattle.tag_id == row['tag_id']).first()
            if not cattle:
                continue  # Skip if cattle not found
            
            feed_record = FeedRecord(
                cattle_id=cattle.id,
                record_date=pd.to_datetime(row['record_date']),
                feed_type=row['feed_type'],
                quantity_kg=float(row['quantity_kg']),
                feeding_time=row.get('feeding_time', ''),
                supplements=row.get('supplements', ''),
                water_intake_liters=float(row.get('water_intake_liters', 0))
            )
            db.add(feed_record)
            saved_count += 1
        
        db.commit()
        
        return {
            "message": f"Successfully uploaded {saved_count} feed records",
            "total_records": len(df),
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/upload/activity")
async def upload_activity_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload activity and behavior data from CSV/Excel file
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type and read accordingly
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Validate required columns
        required_columns = ['tag_id', 'record_date']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_columns}"
            )
        
        # Process and save data
        saved_count = 0
        for _, row in df.iterrows():
            # Find cattle by tag_id
            cattle = db.query(Cattle).filter(Cattle.tag_id == row['tag_id']).first()
            if not cattle:
                continue  # Skip if cattle not found
            
            activity_record = ActivityRecord(
                cattle_id=cattle.id,
                record_date=pd.to_datetime(row['record_date']),
                walking_distance_km=float(row.get('walking_distance_km', 0)),
                grazing_duration_hours=float(row.get('grazing_duration_hours', 0)),
                rumination_time_hours=float(row.get('rumination_time_hours', 0)),
                resting_time_hours=float(row.get('resting_time_hours', 0)),
                activity_level=row.get('activity_level', 'medium')
            )
            db.add(activity_record)
            saved_count += 1
        
        db.commit()
        
        return {
            "message": f"Successfully uploaded {saved_count} activity records",
            "total_records": len(df),
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.post("/upload/health")
async def upload_health_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload health records data from CSV/Excel file
    """
    try:
        # Read file content
        content = await file.read()
        
        # Determine file type and read accordingly
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Validate required columns
        required_columns = ['tag_id', 'record_date']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_columns}"
            )
        
        # Process and save data
        saved_count = 0
        for _, row in df.iterrows():
            # Find cattle by tag_id
            cattle = db.query(Cattle).filter(Cattle.tag_id == row['tag_id']).first()
            if not cattle:
                continue  # Skip if cattle not found
            
            health_record = HealthRecord(
                cattle_id=cattle.id,
                record_date=pd.to_datetime(row['record_date']),
                body_temperature=float(row.get('body_temperature', 0)) if row.get('body_temperature') else None,
                heart_rate=int(row.get('heart_rate', 0)) if row.get('heart_rate') else None,
                vaccination_status=row.get('vaccination_status', ''),
                disease_diagnosed=row.get('disease_diagnosed', ''),
                treatment_given=row.get('treatment_given', ''),
                veterinarian_notes=row.get('veterinarian_notes', '')
            )
            db.add(health_record)
            saved_count += 1
        
        db.commit()
        
        return {
            "message": f"Successfully uploaded {saved_count} health records",
            "total_records": len(df),
            "uploaded_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
