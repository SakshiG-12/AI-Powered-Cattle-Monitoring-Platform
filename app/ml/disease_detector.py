"""
Disease Detection Model using classification algorithms and explainability
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, accuracy_score
# import xgboost as xgb  # Commented out for compatibility
import joblib
import os

class DiseaseDetector:
    """Disease detection and risk assessment model"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        self.model_path = "models/disease_detector.pkl"
        
        # Disease types we can detect
        self.disease_types = [
            'mastitis',
            'digestive_disorder',
            'mineral_deficiency',
            'respiratory_infection',
            'reproductive_disorder',
            'lameness',
            'healthy'
        ]
        
        # Risk factors and their weights
        self.risk_factors = {
            'mastitis': {
                'milk_yield_drop': 0.4,
                'temperature_high': 0.3,
                'poor_hygiene': 0.2,
                'stress_factors': 0.1
            },
            'digestive_disorder': {
                'feed_intake_reduction': 0.4,
                'activity_decrease': 0.3,
                'abnormal_behavior': 0.3
            },
            'mineral_deficiency': {
                'poor_feed_quality': 0.5,
                'weight_loss': 0.3,
                'coat_condition': 0.2
            }
        }
    
    def prepare_features(self, cattle_data, health_history, milk_history, 
                        feed_history, activity_history):
        """Prepare features for disease detection"""
        
        # Calculate cattle age in days
        age_days = (datetime.now() - cattle_data.birth_date).days
        
        # Milk production analysis
        if milk_history and len(milk_history) >= 7:
            recent_yield = np.mean([m.total_daily_yield for m in milk_history[:3]])
            historical_yield = np.mean([m.total_daily_yield for m in milk_history[3:7]])
            yield_drop = (historical_yield - recent_yield) / historical_yield if historical_yield > 0 else 0
            yield_variance = np.var([m.total_daily_yield for m in milk_history[:7]])
        else:
            yield_drop = yield_variance = 0
            recent_yield = 0
        
        # Feed intake analysis
        if feed_history and len(feed_history) >= 3:
            recent_feed = np.mean([f.quantity_kg for f in feed_history[:2]])
            historical_feed = np.mean([f.quantity_kg for f in feed_history[2:5]]) if len(feed_history) >= 5 else recent_feed
            feed_reduction = (historical_feed - recent_feed) / historical_feed if historical_feed > 0 else 0
            avg_water_intake = np.mean([f.water_intake_liters for f in feed_history if f.water_intake_liters])
        else:
            feed_reduction = 0
            avg_water_intake = 0
            recent_feed = 0
        
        # Activity analysis
        if activity_history and len(activity_history) >= 3:
            recent_activity = np.mean([a.grazing_duration_hours + a.rumination_time_hours 
                                     for a in activity_history[:2]])
            historical_activity = np.mean([a.grazing_duration_hours + a.rumination_time_hours 
                                         for a in activity_history[2:5]]) if len(activity_history) >= 5 else recent_activity
            activity_decrease = (historical_activity - recent_activity) / historical_activity if historical_activity > 0 else 0
            avg_resting = np.mean([a.resting_time_hours for a in activity_history])
        else:
            activity_decrease = avg_resting = 0
            recent_activity = 0
        
        # Health history analysis
        recent_disease_count = 0
        avg_temperature = 38.5  # Normal temperature
        avg_heart_rate = 70     # Normal heart rate
        
        if health_history:
            # Count recent diseases
            recent_diseases = [h for h in health_history[:5] 
                             if h.disease_diagnosed and h.disease_diagnosed.strip()]
            recent_disease_count = len(recent_diseases)
            
            # Calculate average vital signs
            temperatures = [h.body_temperature for h in health_history 
                          if h.body_temperature and h.body_temperature > 0]
            heart_rates = [h.heart_rate for h in health_history 
                          if h.heart_rate and h.heart_rate > 0]
            
            if temperatures:
                avg_temperature = np.mean(temperatures)
            if heart_rates:
                avg_heart_rate = np.mean(heart_rates)
        
        # Breed encoding
        breed_encoded = self._encode_breed(cattle_data.breed)
        
        # Lactation stage
        if milk_history:
            latest_lactation = milk_history[0].lactation_stage
            lactation_encoded = self._encode_lactation_stage(latest_lactation)
            parity = milk_history[0].parity or 1
        else:
            lactation_encoded = 2
            parity = 1
        
        # Create feature vector
        features = np.array([
            age_days,
            cattle_data.weight,
            recent_yield,
            yield_drop,
            yield_variance,
            recent_feed,
            feed_reduction,
            avg_water_intake,
            recent_activity,
            activity_decrease,
            avg_resting,
            avg_temperature,
            avg_heart_rate,
            recent_disease_count,
            breed_encoded,
            lactation_encoded,
            parity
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
    
    def predict_disease_risk(self, cattle_data, health_history, milk_history, 
                           feed_history, activity_history) -> Dict[str, Any]:
        """Predict disease risks for a cattle"""
        
        try:
            # If model is not trained, use rule-based detection
            if not self.is_trained:
                return self._rule_based_detection(cattle_data, health_history, milk_history, 
                                                feed_history, activity_history)
            
            # Load model if exists
            if os.path.exists(self.model_path):
                model_data = joblib.load(self.model_path)
                self.model = model_data['model']
                self.scaler = model_data['scaler']
                self.is_trained = True
            
            # Prepare features
            features = self.prepare_features(cattle_data, health_history, milk_history, 
                                           feed_history, activity_history)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Predict disease probabilities
            disease_probs = self.model.predict_proba(features_scaled)[0]
            
            # Create disease risk dictionary
            disease_risks = {}
            for i, disease in enumerate(self.disease_types):
                disease_risks[disease] = {
                    'probability': round(disease_probs[i], 3),
                    'risk_level': self._get_risk_level(disease_probs[i]),
                    'confidence': 0.85 if self.is_trained else 0.65
                }
            
            return disease_risks
            
        except Exception as e:
            print(f"Disease prediction error: {e}")
            # Fallback to rule-based detection
            return self._rule_based_detection(cattle_data, health_history, milk_history, 
                                            feed_history, activity_history)
    
    def _rule_based_detection(self, cattle_data, health_history, milk_history, 
                            feed_history, activity_history) -> Dict[str, Any]:
        """Fallback rule-based disease detection"""
        
        disease_risks = {}
        
        # Initialize all diseases with low risk
        for disease in self.disease_types:
            disease_risks[disease] = {
                'probability': 0.05,
                'risk_level': 'Low',
                'confidence': 0.65
            }
        
        # Mastitis detection
        mastitis_risk = 0.05
        if milk_history and len(milk_history) >= 3:
            recent_yield = np.mean([m.total_daily_yield for m in milk_history[:3]])
            historical_yield = np.mean([m.total_daily_yield for m in milk_history[3:6]]) if len(milk_history) >= 6 else recent_yield
            yield_drop = (historical_yield - recent_yield) / historical_yield if historical_yield > 0 else 0
            
            if yield_drop > 0.15:  # 15% drop in yield
                mastitis_risk += 0.3
            if yield_drop > 0.25:  # 25% drop in yield
                mastitis_risk += 0.2
        
        # Check temperature
        if health_history:
            recent_temp = health_history[0].body_temperature if health_history[0].body_temperature else 38.5
            if recent_temp > 39.5:
                mastitis_risk += 0.2
        
        disease_risks['mastitis'] = {
            'probability': min(mastitis_risk, 0.95),
            'risk_level': self._get_risk_level(mastitis_risk),
            'confidence': 0.65
        }
        
        # Digestive disorder detection
        digestive_risk = 0.05
        if feed_history and len(feed_history) >= 3:
            recent_feed = np.mean([f.quantity_kg for f in feed_history[:2]])
            historical_feed = np.mean([f.quantity_kg for f in feed_history[2:5]]) if len(feed_history) >= 5 else recent_feed
            feed_reduction = (historical_feed - recent_feed) / historical_feed if historical_feed > 0 else 0
            
            if feed_reduction > 0.2:  # 20% reduction in feed intake
                digestive_risk += 0.3
            if feed_reduction > 0.3:  # 30% reduction in feed intake
                digestive_risk += 0.2
        
        disease_risks['digestive_disorder'] = {
            'probability': min(digestive_risk, 0.95),
            'risk_level': self._get_risk_level(digestive_risk),
            'confidence': 0.65
        }
        
        # Mineral deficiency detection
        mineral_risk = 0.05
        if feed_history:
            # Check feed quality indicators
            avg_water = np.mean([f.water_intake_liters for f in feed_history if f.water_intake_liters])
            if avg_water < 30:  # Low water intake
                mineral_risk += 0.2
        
        # Check for weight loss (simplified)
        if cattle_data.weight < 400:  # Assuming adult cattle should be heavier
            mineral_risk += 0.15
        
        disease_risks['mineral_deficiency'] = {
            'probability': min(mineral_risk, 0.95),
            'risk_level': self._get_risk_level(mineral_risk),
            'confidence': 0.65
        }
        
        # Set healthy probability based on other risks
        total_risk = sum(d['probability'] for d in disease_risks.values() if d['probability'] > 0.1)
        disease_risks['healthy'] = {
            'probability': max(0.05, 1.0 - total_risk),
            'risk_level': 'High' if disease_risks['healthy']['probability'] > 0.8 else 'Medium',
            'confidence': 0.65
        }
        
        return disease_risks
    
    def _get_risk_level(self, probability: float) -> str:
        """Convert probability to risk level"""
        if probability >= 0.7:
            return 'High'
        elif probability >= 0.4:
            return 'Medium'
        else:
            return 'Low'
    
    def get_recommendations(self, disease_risks: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on disease risks"""
        recommendations = []
        
        for disease, risk_data in disease_risks.items():
            if disease == 'healthy':
                continue
                
            probability = risk_data['probability']
            risk_level = risk_data['risk_level']
            
            if risk_level == 'High' and probability > 0.6:
                if disease == 'mastitis':
                    recommendations.extend([
                        "Immediate veterinary consultation required for mastitis",
                        "Check udder for inflammation and abnormal milk",
                        "Improve milking hygiene practices",
                        "Consider antibiotic treatment as prescribed by veterinarian"
                    ])
                elif disease == 'digestive_disorder':
                    recommendations.extend([
                        "Monitor feed intake closely",
                        "Check for signs of bloating or discomfort",
                        "Consider dietary adjustments",
                        "Ensure adequate water availability"
                    ])
                elif disease == 'mineral_deficiency':
                    recommendations.extend([
                        "Review mineral supplementation program",
                        "Check feed quality and composition",
                        "Consider blood tests for mineral levels",
                        "Improve pasture management"
                    ])
            elif risk_level == 'Medium' and probability > 0.3:
                if disease == 'mastitis':
                    recommendations.append("Monitor milk yield and udder condition closely")
                elif disease == 'digestive_disorder':
                    recommendations.append("Watch for changes in feeding behavior")
                elif disease == 'mineral_deficiency':
                    recommendations.append("Review nutrition program and supplement levels")
        
        # General recommendations
        if not recommendations:
            recommendations.append("Continue regular monitoring and maintain good husbandry practices")
        
        # Add preventive measures
        recommendations.extend([
            "Ensure clean and comfortable housing",
            "Maintain regular vaccination schedule",
            "Monitor environmental conditions",
            "Keep detailed health and production records"
        ])
        
        return list(set(recommendations))  # Remove duplicates
    
    def train_model(self, training_data: pd.DataFrame):
        """Train the disease detection model"""
        try:
            # Separate features and target
            feature_columns = [col for col in training_data.columns if col != 'disease_type']
            X = training_data[feature_columns]
            y = training_data['disease_type']
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train Random Forest model
            self.model = RandomForestClassifier(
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
