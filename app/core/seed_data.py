"""
Database seeding script with synthetic data
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from datetime import datetime
import pandas as pd

from app.core.database import SessionLocal, engine
from app.models.cattle import *
from app.ml.data_generator import SyntheticDataGenerator

def seed_database():
    """Seed the database with synthetic data"""
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_cattle = db.query(Cattle).count()
        if existing_cattle > 0:
            print(f"Database already contains {existing_cattle} cattle records. Skipping seeding.")
            return
        
        print("Generating synthetic data...")
        generator = SyntheticDataGenerator()
        data = generator.generate_all_data(num_cattle=30, days_back=90)
        
        # Seed cattle data
        print("Seeding cattle data...")
        for _, row in data['cattle'].iterrows():
            cattle = Cattle(
                tag_id=row['tag_id'],
                breed=row['breed'],
                birth_date=datetime.strptime(row['birth_date'], '%Y-%m-%d'),
                weight=row['weight'],
                gender=row['gender']
            )
            db.add(cattle)
        
        db.commit()
        print(f"Seeded {len(data['cattle'])} cattle records")
        
        # Get cattle ID mapping
        cattle_mapping = {cattle.tag_id: cattle.id for cattle in db.query(Cattle).all()}
        
        # Seed milk data
        print("Seeding milk data...")
        for _, row in data['milk'].iterrows():
            if row['tag_id'] in cattle_mapping:
                milk_record = MilkRecord(
                    cattle_id=cattle_mapping[row['tag_id']],
                    record_date=datetime.strptime(row['record_date'], '%Y-%m-%d'),
                    morning_yield=row['morning_yield'],
                    evening_yield=row['evening_yield'],
                    total_daily_yield=row['total_daily_yield'],
                    lactation_stage=row['lactation_stage'],
                    parity=row['parity']
                )
                db.add(milk_record)
        
        db.commit()
        print(f"Seeded {len(data['milk'])} milk records")
        
        # Seed feed data
        print("Seeding feed data...")
        for _, row in data['feed'].iterrows():
            if row['tag_id'] in cattle_mapping:
                feed_record = FeedRecord(
                    cattle_id=cattle_mapping[row['tag_id']],
                    record_date=datetime.strptime(row['record_date'], '%Y-%m-%d'),
                    feed_type=row['feed_type'],
                    quantity_kg=row['quantity_kg'],
                    feeding_time=row['feeding_time'],
                    supplements=row['supplements'],
                    water_intake_liters=row['water_intake_liters']
                )
                db.add(feed_record)
        
        db.commit()
        print(f"Seeded {len(data['feed'])} feed records")
        
        # Seed activity data
        print("Seeding activity data...")
        for _, row in data['activity'].iterrows():
            if row['tag_id'] in cattle_mapping:
                activity_record = ActivityRecord(
                    cattle_id=cattle_mapping[row['tag_id']],
                    record_date=datetime.strptime(row['record_date'], '%Y-%m-%d'),
                    walking_distance_km=row['walking_distance_km'],
                    grazing_duration_hours=row['grazing_duration_hours'],
                    rumination_time_hours=row['rumination_time_hours'],
                    resting_time_hours=row['resting_time_hours'],
                    activity_level=row['activity_level']
                )
                db.add(activity_record)
        
        db.commit()
        print(f"Seeded {len(data['activity'])} activity records")
        
        # Seed health data
        print("Seeding health data...")
        for _, row in data['health'].iterrows():
            if row['tag_id'] in cattle_mapping:
                health_record = HealthRecord(
                    cattle_id=cattle_mapping[row['tag_id']],
                    record_date=datetime.strptime(row['record_date'], '%Y-%m-%d'),
                    body_temperature=row['body_temperature'] if row['body_temperature'] > 0 else None,
                    heart_rate=int(row['heart_rate']) if row['heart_rate'] > 0 else None,
                    vaccination_status=row['vaccination_status'],
                    disease_diagnosed=row['disease_diagnosed'],
                    treatment_given=row['treatment_given'],
                    veterinarian_notes=row['veterinarian_notes']
                )
                db.add(health_record)
        
        db.commit()
        print(f"Seeded {len(data['health'])} health records")
        
        # Seed environment data
        print("Seeding environment data...")
        for _, row in data['environment'].iterrows():
            environment_record = EnvironmentRecord(
                record_date=datetime.strptime(row['record_date'], '%Y-%m-%d'),
                temperature_celsius=row['temperature_celsius'],
                humidity_percentage=row['humidity_percentage'],
                season=row['season'],
                ventilation_quality=row['ventilation_quality'],
                cleanliness_score=row['cleanliness_score'],
                weather_conditions=row['weather_conditions']
            )
            db.add(environment_record)
        
        db.commit()
        print(f"Seeded {len(data['environment'])} environment records")
        
        print("Database seeding completed successfully!")
        
        # Print summary
        print("\nDatabase Summary:")
        print(f"Total Cattle: {db.query(Cattle).count()}")
        print(f"Total Milk Records: {db.query(MilkRecord).count()}")
        print(f"Total Feed Records: {db.query(FeedRecord).count()}")
        print(f"Total Activity Records: {db.query(ActivityRecord).count()}")
        print(f"Total Health Records: {db.query(HealthRecord).count()}")
        print(f"Total Environment Records: {db.query(EnvironmentRecord).count()}")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
