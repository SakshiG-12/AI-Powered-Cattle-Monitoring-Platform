# npm 
""" Milk Yield Prediction Model using XGBoost and time series analysis """
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
# import xgboost as xgb  
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
import os

class YieldPredictor:
    """Milk yield prediction model"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        self.model_path = "models/yield_predictor.pkl"
        
    def prepare_features(self, cattle_data, milk_history, feed_history, 
                        activity_history, environment_data):
        """Prepare features for prediction"""
        
        # Calculate cattle age in days
        age_days = (datetime.now() - cattle_data.birth_date).days
        
        # Calculate average milk yield from history
        if milk_history:
            avg_yield_7d = np.mean([m.total_daily_yield for m in milk_history[:7]])
            avg_yield_30d = np.mean([m.total_daily_yield for m in milk_history])
            yield_trend = np.polyfit(range(min(7, len(milk_history))), 
                                   [m.total_daily_yield for m in milk_history[:7]], 1)[0]
        else:
            avg_yield_7d = avg_yield_30d = yield_trend = 0
        
        # Calculate feed metrics
        if feed_history:
            avg_feed_quantity = np.mean([f.quantity_kg for f in feed_history])
            total_feed_types = len(set(f.feed_type for f in feed_history))
            avg_water_intake = np.mean([f.water_intake_liters for f in feed_history if f.water_intake_liters])
        else:
            avg_feed_quantity = avg_water_intake = 0
            total_feed_types = 1
        
        # Calculate activity metrics
        if activity_history:
            avg_activity_hours = np.mean([a.grazing_duration_hours + a.rumination_time_hours 
                                        for a in activity_history])
            avg_resting_hours = np.mean([a.resting_time_hours for a in activity_history])
            avg_walking_distance = np.mean([a.walking_distance_km for a in activity_history])
        else:
            avg_activity_hours = avg_resting_hours = avg_walking_distance = 0
        
        # Environment features
        if environment_data:
            temperature = environment_data.temperature_celsius
            humidity = environment_data.humidity_percentage
            season_encoded = self._encode_season(environment_data.season)
        else:
            temperature = 25.0  # Default temperature
            humidity = 60.0     # Default humidity
            season_encoded = 2  # Default season (summer)
        
        # Breed encoding
        breed_encoded = self._encode_breed(cattle_data.breed)
        
        # Lactation stage from latest milk record
        if milk_history:
            latest_lactation = milk_history[0].lactation_stage
            lactation_encoded = self._encode_lactation_stage(latest_lactation)
            parity = milk_history[0].parity or 1
        else:
            lactation_encoded = 2  # Mid-lactation
            parity = 1
        
        # Create feature vector
        features = np.array([
            age_days,
            cattle_data.weight,
            avg_yield_7d,
            avg_yield_30d,
            yield_trend,
            avg_feed_quantity,
            avg_water_intake,
            avg_activity_hours,
            avg_resting_hours,
            avg_walking_distance,
            temperature,
            humidity,
            breed_encoded,
            lactation_encoded,
            parity,
            season_encoded,
            total_feed_types
        ])
        
        return features.reshape(1, -1)
    
    def _encode_breed(self, breed: str) -> int:
        """Encode breed to numeric value"""
        breed_mapping = {
            'holstein': 1, 'friesian': 2, 'jersey': 3, 'guernsey': 4,
            'brown_swiss': 5, 'ayrshire': 6, 'sahiwal': 7, 'gir': 8,
            'other': 9
        }
        return breed_mapping.get(breed.lower(), 9)
    
    def _encode_lactation_stage(self, stage: str) -> int:
        """Encode lactation stage to numeric value"""
        stage_mapping = {
            'early': 1, 'mid': 2, 'late': 3, 'dry': 4
        }
        return stage_mapping.get(stage.lower(), 2)
    
    def _encode_season(self, season: str) -> int:
        """Encode season to numeric value"""
        season_mapping = {
            'winter': 1, 'spring': 2, 'summer': 3, 'autumn': 4
        }
        return season_mapping.get(season.lower(), 3)
    
    def train_model(self, training_data: pd.DataFrame):
        """Train the yield prediction model"""
        try:
            # Separate features and target
            feature_columns = [col for col in training_data.columns if col != 'daily_yield']
            X = training_data[feature_columns]
            y = training_data['daily_yield']
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train Random Forest model (fallback to sklearn)
            from sklearn.ensemble import RandomForestRegressor
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            
            self.model.fit(X_scaled, y)
            self.is_trained = True
            
            # Save model
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            joblib.dump({
                'model': self.model,
                'scaler': self.scaler,
                'feature_columns': feature_columns
            }, self.model_path)
            
            return True
            
        except Exception as e:
            print(f"Training failed: {e}")
            return False
    
    def predict_yield(self, cattle_data, milk_history, feed_history, 
                     activity_history, environment_data, days_ahead: int = 7) -> List[Dict]:
        """Predict milk yield for next N days"""
        
        predictions = []
        
        try:
            # If model is not trained, use rule-based prediction
            if not self.is_trained:
                return self._rule_based_prediction(cattle_data, milk_history, days_ahead)
            
            # Load model if exists
            if os.path.exists(self.model_path):
                model_data = joblib.load(self.model_path)
                self.model = model_data['model']
                self.scaler = model_data['scaler']
                self.is_trained = True
            
            # Prepare features for each day
            for day in range(1, days_ahead + 1):
                # Adjust environment for future days (simple seasonality)
                future_temp = environment_data.temperature_celsius if environment_data else 25.0
                future_humidity = environment_data.humidity_percentage if environment_data else 60.0
                
                # Create future environment object
                class FutureEnvironment:
                    def __init__(self, temp, humidity, season):
                        self.temperature_celsius = temp
                        self.humidity_percentage = humidity
                        self.season = season
                
                future_env = FutureEnvironment(
                    future_temp + np.sin(day * 0.1) * 2,  # Temperature variation
                    future_humidity + np.cos(day * 0.1) * 5,  # Humidity variation
                    environment_data.season if environment_data else 'summer'
                )
                
                # Prepare features
                features = self.prepare_features(
                    cattle_data, milk_history, feed_history, 
                    activity_history, future_env
                )
                
                # Scale features
                features_scaled = self.scaler.transform(features)
                
                # Predict yield
                predicted_yield = self.model.predict(features_scaled)[0]
                
                # Apply realistic constraints
                predicted_yield = max(0, min(predicted_yield, 50))  # 0-50 liters range
                
                predictions.append({
                    "day": day,
                    "predicted_yield": round(predicted_yield, 2),
                    "date": (datetime.now() + timedelta(days=day)).strftime("%Y-%m-%d"),
                    "confidence": 0.85 if self.is_trained else 0.65
                })
            
            return predictions
            
        except Exception as e:
            print(f"Prediction error: {e}")
            # Fallback to rule-based prediction
            return self._rule_based_prediction(cattle_data, milk_history, days_ahead)
    
    def _rule_based_prediction(self, cattle_data, milk_history, days_ahead: int) -> List[Dict]:
        """Fallback rule-based prediction when ML model is not available"""
        
        predictions = []
        
        # Base yield based on breed and age
        breed_base_yield = {
            'holstein': 25, 'friesian': 23, 'jersey': 20, 'guernsey': 18,
            'brown_swiss': 22, 'ayrshire': 21, 'sahiwal': 15, 'gir': 12
        }
        
        base_yield = breed_base_yield.get(cattle_data.breed.lower(), 20)
        
        # Age factor (peak around 3-6 years)
        age_years = (datetime.now() - cattle_data.birth_date).days / 365.25
        if age_years < 2:
            age_factor = 0.7  # Young cows produce less
        elif age_years < 7:
            age_factor = 1.0  # Peak production
        else:
            age_factor = 0.9  # Slightly declining with age
        
        # Historical trend
        if milk_history and len(milk_history) >= 3:
            recent_yield = np.mean([m.total_daily_yield for m in milk_history[:3]])
            trend_factor = recent_yield / base_yield
        else:
            trend_factor = 1.0
        
        # Seasonal variation
        current_month = datetime.now().month
        if current_month in [12, 1, 2]:  # Winter
            seasonal_factor = 0.95
        elif current_month in [3, 4, 5]:  # Spring
            seasonal_factor = 1.05
        elif current_month in [6, 7, 8]:  # Summer
            seasonal_factor = 0.90
        else:  # Autumn
            seasonal_factor = 1.0
        
        for day in range(1, days_ahead + 1):
            # Add some daily variation
            daily_variation = 1 + np.random.normal(0, 0.1)
            
            predicted_yield = base_yield * age_factor * trend_factor * seasonal_factor * daily_variation
            predicted_yield = max(0, min(predicted_yield, 50))  # Realistic range
            
            predictions.append({
                "day": day,
                "predicted_yield": round(predicted_yield, 2),
                "date": (datetime.now() + timedelta(days=day)).strftime("%Y-%m-%d"),
                "confidence": 0.65
            })
        
        return predictions
