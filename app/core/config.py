"""
Configuration settings for the Cattle Monitoring Platform
"""
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    database_url: str = "sqlite:///./cattle_monitoring.db"
    
    # ML Models
    model_path: str = "./models"
    
    # API
    api_title: str = "Cattle Monitoring Platform API"
    api_version: str = "1.0.0"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # File upload
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: list = [".csv", ".xlsx", ".xls"]
    
    class Config:
        env_file = ".env"

settings = Settings()
