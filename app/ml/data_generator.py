"""
Synthetic Data Generator for realistic cattle farm data
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any
import random

class SyntheticDataGenerator:
    """Generate realistic synthetic data for cattle monitoring platform"""
    
    def __init__(self):
        self.breeds = [
            'Holstein', 'Friesian', 'Jersey', 'Guernsey', 
            'Brown Swiss', 'Ayrshire', 'Sahiwal', 'Gir'
        ]
        
        self.lactation_stages = ['early', 'mid', 'late', 'dry']
        self.feed_types = [
            'Grass Hay', 'Alfalfa', 'Corn Silage', 'Mixed Feed',
            'Concentrate', 'Mineral Supplement', 'Water'
        ]
        self.seasons = ['winter', 'spring', 'summer', 'autumn']
        self.diseases = [
            'mastitis', 'digestive_disorder', 'mineral_deficiency',
            'respiratory_infection', 'reproductive_disorder', 'lameness'
        ]
        
        # Breed-specific characteristics
        self.breed_characteristics = {
            'Holstein': {'base_yield': 25, 'weight_range': (550, 750), 'age_peak': 5},
            'Friesian': {'base_yield': 23, 'weight_range': (500, 700), 'age_peak': 4},
            'Jersey': {'base_yield': 20, 'weight_range': (350, 450), 'age_peak': 4},
            'Guernsey': {'base_yield': 18, 'weight_range': (400, 500), 'age_peak': 4},
            'Brown Swiss': {'base_yield': 22, 'weight_range': (500, 650), 'age_peak': 5},
            'Ayrshire': {'base_yield': 21, 'weight_range': (450, 600), 'age_peak': 4},
            'Sahiwal': {'base_yield': 15, 'weight_range': (400, 500), 'age_peak': 6},
            'Gir': {'base_yield': 12, 'weight_range': (350, 450), 'age_peak': 6}
        }
    
    def generate_cattle_data(self, num_cattle: int = 50) -> pd.DataFrame:
        """Generate synthetic cattle master data"""
        
        cattle_data = []
        
        for i in range(num_cattle):
            breed = random.choice(self.breeds)
            breed_info = self.breed_characteristics[breed]
            
            # Generate birth date (age between 1-12 years)
            age_years = random.uniform(1, 12)
            birth_date = datetime.now() - timedelta(days=int(age_years * 365.25))
            
            # Generate weight based on breed and age
            base_weight = random.uniform(*breed_info['weight_range'])
            age_factor = min(1.0, age_years / breed_info['age_peak'])
            weight = base_weight * (0.7 + 0.3 * age_factor)
            
            cattle_data.append({
                'tag_id': f'CT{1000 + i:04d}',
                'breed': breed,
                'birth_date': birth_date.strftime('%Y-%m-%d'),
                'weight': round(weight, 1),
                'gender': random.choices(['female', 'male'], weights=[0.95, 0.05])[0]
            })
        
        return pd.DataFrame(cattle_data)
    
    def generate_milk_data(self, cattle_df: pd.DataFrame, days_back: int = 90) -> pd.DataFrame:
        """Generate synthetic milk production data"""
        
        milk_data = []
        start_date = datetime.now() - timedelta(days=days_back)
        
        for _, cattle in cattle_df.iterrows():
            breed_info = self.breed_characteristics[cattle['breed']]
            base_yield = breed_info['base_yield']
            
            # Calculate age factor
            age_years = (datetime.now() - datetime.strptime(cattle['birth_date'], '%Y-%m-%d')).days / 365.25
            age_factor = min(1.0, age_years / breed_info['age_peak'])
            
            # Generate lactation cycle
            lactation_cycle = self._generate_lactation_cycle(days_back)
            
            for day_offset in range(days_back):
                current_date = start_date + timedelta(days=day_offset)
                stage = lactation_cycle[day_offset]
                
                # Base yield adjusted for lactation stage
                stage_factors = {'early': 0.7, 'mid': 1.0, 'late': 0.8, 'dry': 0.0}
                stage_factor = stage_factors[stage]
                
                # Seasonal variation
                seasonal_factor = self._get_seasonal_factor(current_date)
                
                # Random variation
                daily_variation = random.uniform(0.85, 1.15)
                
                # Calculate yields
                morning_yield = (base_yield * 0.6 * age_factor * stage_factor * 
                               seasonal_factor * daily_variation)
                evening_yield = (base_yield * 0.4 * age_factor * stage_factor * 
                               seasonal_factor * daily_variation * random.uniform(0.9, 1.1))
                
                # Ensure realistic values
                morning_yield = max(0, min(morning_yield, 30))
                evening_yield = max(0, min(evening_yield, 25))
                total_yield = morning_yield + evening_yield
                
                # Determine parity based on age
                parity = max(1, int(age_years - 1))
                
                milk_data.append({
                    'tag_id': cattle['tag_id'],
                    'record_date': current_date.strftime('%Y-%m-%d'),
                    'morning_yield': round(morning_yield, 2),
                    'evening_yield': round(evening_yield, 2),
                    'total_daily_yield': round(total_yield, 2),
                    'lactation_stage': stage,
                    'parity': parity
                })
        
        return pd.DataFrame(milk_data)
    
    def generate_feed_data(self, cattle_df: pd.DataFrame, days_back: int = 30) -> pd.DataFrame:
        """Generate synthetic feed and nutrition data"""
        
        feed_data = []
        start_date = datetime.now() - timedelta(days=days_back)
        
        for _, cattle in cattle_df.iterrows():
            weight = cattle['weight']
            
            for day_offset in range(days_back):
                current_date = start_date + timedelta(days=day_offset)
                
                # Generate 2-3 feedings per day
                num_feedings = random.choices([2, 3], weights=[0.3, 0.7])[0]
                
                for feeding in range(num_feedings):
                    # Feed type selection
                    if feeding == 0:  # Morning feeding
                        feed_type = random.choices(
                            ['Grass Hay', 'Alfalfa', 'Corn Silage'],
                            weights=[0.4, 0.3, 0.3]
                        )[0]
                    else:  # Afternoon/Evening feeding
                        feed_type = random.choices(
                            ['Mixed Feed', 'Concentrate', 'Mineral Supplement'],
                            weights=[0.5, 0.3, 0.2]
                        )[0]
                    
                    # Quantity based on feed type and cattle weight
                    if feed_type in ['Grass Hay', 'Alfalfa']:
                        quantity = random.uniform(8, 15)  # kg
                    elif feed_type == 'Corn Silage':
                        quantity = random.uniform(10, 20)  # kg
                    elif feed_type == 'Mixed Feed':
                        quantity = random.uniform(3, 6)  # kg
                    elif feed_type == 'Concentrate':
                        quantity = random.uniform(2, 4)  # kg
                    else:  # Mineral Supplement
                        quantity = random.uniform(0.1, 0.3)  # kg
                    
                    # Water intake
                    water_intake = random.uniform(25, 50)  # liters
                    
                    feed_data.append({
                        'tag_id': cattle['tag_id'],
                        'record_date': current_date.strftime('%Y-%m-%d'),
                        'feed_type': feed_type,
                        'quantity_kg': round(quantity, 2),
                        'feeding_time': ['morning', 'afternoon', 'evening'][feeding],
                        'supplements': random.choice(['', 'Vitamin A', 'Calcium', 'Phosphorus']),
                        'water_intake_liters': round(water_intake, 1)
                    })
        
        return pd.DataFrame(feed_data)
    
    def generate_activity_data(self, cattle_df: pd.DataFrame, days_back: int = 30) -> pd.DataFrame:
        """Generate synthetic activity and behavior data"""
        
        activity_data = []
        start_date = datetime.now() - timedelta(days=days_back)
        
        for _, cattle in cattle_df.iterrows():
            for day_offset in range(days_back):
                current_date = start_date + timedelta(days=day_offset)
                
                # Generate activity data
                grazing_hours = random.uniform(4, 8)
                rumination_hours = random.uniform(6, 10)
                resting_hours = random.uniform(6, 10)
                walking_distance = random.uniform(2, 8)
                
                # Activity level based on total activity
                total_activity = grazing_hours + rumination_hours
                if total_activity > 14:
                    activity_level = 'high'
                elif total_activity > 10:
                    activity_level = 'medium'
                else:
                    activity_level = 'low'
                
                activity_data.append({
                    'tag_id': cattle['tag_id'],
                    'record_date': current_date.strftime('%Y-%m-%d'),
                    'walking_distance_km': round(walking_distance, 2),
                    'grazing_duration_hours': round(grazing_hours, 2),
                    'rumination_time_hours': round(rumination_hours, 2),
                    'resting_time_hours': round(resting_hours, 2),
                    'activity_level': activity_level
                })
        
        return pd.DataFrame(activity_data)
    
    def generate_health_data(self, cattle_df: pd.DataFrame, days_back: int = 90) -> pd.DataFrame:
        """Generate synthetic health records data"""
        
        health_data = []
        start_date = datetime.now() - timedelta(days=days_back)
        
        for _, cattle in cattle_df.iterrows():
            # Generate health records (not daily, but weekly/bi-weekly)
            for day_offset in range(0, days_back, random.choice([7, 14, 21])):
                current_date = start_date + timedelta(days=day_offset)
                
                # Normal vital signs
                body_temperature = random.uniform(38.0, 39.0)  # Normal range
                heart_rate = random.randint(60, 80)  # Normal range
                
                # Occasionally introduce health issues
                if random.random() < 0.05:  # 5% chance of health issue
                    disease = random.choice(self.diseases)
                    
                    if disease == 'mastitis':
                        body_temperature = random.uniform(39.5, 41.0)
                        heart_rate = random.randint(80, 100)
                        treatment = 'Antibiotic treatment prescribed'
                        notes = 'Udder inflammation observed, milk quality affected'
                    elif disease == 'digestive_disorder':
                        body_temperature = random.uniform(38.5, 39.5)
                        treatment = 'Dietary adjustment recommended'
                        notes = 'Reduced appetite, monitor feed intake'
                    else:
                        treatment = 'Monitor closely, symptomatic treatment'
                        notes = f'Signs of {disease} observed'
                else:
                    disease = ''
                    treatment = ''
                    notes = 'Healthy, no issues observed'
                
                # Vaccination status (random)
                vaccination_status = random.choice([
                    'Up to date', 'Due for vaccination', 'Recently vaccinated'
                ])
                
                health_data.append({
                    'tag_id': cattle['tag_id'],
                    'record_date': current_date.strftime('%Y-%m-%d'),
                    'body_temperature': round(body_temperature, 1),
                    'heart_rate': heart_rate,
                    'vaccination_status': vaccination_status,
                    'disease_diagnosed': disease,
                    'treatment_given': treatment,
                    'veterinarian_notes': notes
                })
        
        return pd.DataFrame(health_data)
    
    def generate_environment_data(self, days_back: int = 90) -> pd.DataFrame:
        """Generate synthetic environment conditions data"""
        
        environment_data = []
        start_date = datetime.now() - timedelta(days=days_back)
        
        for day_offset in range(days_back):
            current_date = start_date + timedelta(days=day_offset)
            
            # Seasonal temperature and humidity
            month = current_date.month
            if month in [12, 1, 2]:  # Winter
                season = 'winter'
                base_temp = 15
                base_humidity = 70
            elif month in [3, 4, 5]:  # Spring
                season = 'spring'
                base_temp = 25
                base_humidity = 60
            elif month in [6, 7, 8]:  # Summer
                season = 'summer'
                base_temp = 35
                base_humidity = 80
            else:  # Autumn
                season = 'autumn'
                base_temp = 20
                base_humidity = 65
            
            # Add daily variation
            temperature = base_temp + random.uniform(-5, 5)
            humidity = base_humidity + random.uniform(-10, 10)
            
            # Ventilation and cleanliness (correlated with season)
            if season == 'summer':
                ventilation = random.choices(['good', 'excellent'], weights=[0.3, 0.7])[0]
                cleanliness = random.randint(7, 10)
            elif season == 'winter':
                ventilation = random.choices(['poor', 'fair'], weights=[0.4, 0.6])[0]
                cleanliness = random.randint(5, 8)
            else:
                ventilation = random.choices(['fair', 'good'], weights=[0.4, 0.6])[0]
                cleanliness = random.randint(6, 9)
            
            # Weather conditions
            weather_conditions = random.choice([
                'Clear', 'Partly Cloudy', 'Cloudy', 'Rainy', 'Foggy'
            ])
            
            environment_data.append({
                'record_date': current_date.strftime('%Y-%m-%d'),
                'temperature_celsius': round(temperature, 1),
                'humidity_percentage': round(humidity, 1),
                'season': season,
                'ventilation_quality': ventilation,
                'cleanliness_score': cleanliness,
                'weather_conditions': weather_conditions
            })
        
        return pd.DataFrame(environment_data)
    
    def _generate_lactation_cycle(self, days: int) -> List[str]:
        """Generate a realistic lactation cycle for a cow"""
        cycle = []
        
        # Lactation cycle: 305 days lactation + 60 days dry period
        lactation_days = 305
        dry_days = 60
        
        # Determine current position in cycle
        cycle_position = random.randint(0, lactation_days + dry_days - 1)
        
        for day in range(days):
            current_day = (cycle_position + day) % (lactation_days + dry_days)
            
            if current_day < lactation_days:
                # Lactation period
                if current_day < 60:
                    stage = 'early'
                elif current_day < 240:
                    stage = 'mid'
                else:
                    stage = 'late'
            else:
                # Dry period
                stage = 'dry'
            
            cycle.append(stage)
        
        return cycle
    
    def _get_seasonal_factor(self, date: datetime) -> float:
        """Get seasonal factor for milk production"""
        month = date.month
        
        # Seasonal factors (based on typical dairy production patterns)
        if month in [12, 1, 2]:  # Winter
            return 0.95
        elif month in [3, 4, 5]:  # Spring
            return 1.05
        elif month in [6, 7, 8]:  # Summer
            return 0.90
        else:  # Autumn
            return 1.0
    
    def generate_all_data(self, num_cattle: int = 50, days_back: int = 90) -> Dict[str, pd.DataFrame]:
        """Generate all synthetic data for the cattle monitoring platform"""
        
        print(f"Generating synthetic data for {num_cattle} cattle over {days_back} days...")
        
        # Generate cattle master data
        cattle_df = self.generate_cattle_data(num_cattle)
        print(f"Generated {len(cattle_df)} cattle records")
        
        # Generate milk production data
        milk_df = self.generate_milk_data(cattle_df, days_back)
        print(f"Generated {len(milk_df)} milk records")
        
        # Generate feed data (last 30 days)
        feed_df = self.generate_feed_data(cattle_df, min(30, days_back))
        print(f"Generated {len(feed_df)} feed records")
        
        # Generate activity data (last 30 days)
        activity_df = self.generate_activity_data(cattle_df, min(30, days_back))
        print(f"Generated {len(activity_df)} activity records")
        
        # Generate health data (last 90 days)
        health_df = self.generate_health_data(cattle_df, days_back)
        print(f"Generated {len(health_df)} health records")
        
        # Generate environment data
        environment_df = self.generate_environment_data(days_back)
        print(f"Generated {len(environment_df)} environment records")
        
        return {
            'cattle': cattle_df,
            'milk': milk_df,
            'feed': feed_df,
            'activity': activity_df,
            'health': health_df,
            'environment': environment_df
        }
    
    def save_data_to_csv(self, data_dict: Dict[str, pd.DataFrame], output_dir: str = "data"):
        """Save generated data to CSV files"""
        import os
        
        os.makedirs(output_dir, exist_ok=True)
        
        for data_type, df in data_dict.items():
            filename = f"{output_dir}/{data_type}_data.csv"
            df.to_csv(filename, index=False)
            print(f"Saved {data_type} data to {filename}")

# Example usage
if __name__ == "__main__":
    generator = SyntheticDataGenerator()
    data = generator.generate_all_data(num_cattle=20, days_back=60)
    generator.save_data_to_csv(data)
