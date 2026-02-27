"""
Main FastAPI application for Cattle Monitoring Platform
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

from app.api import predictions, data_upload, cattle_management
from app.core.config import settings
from app.core.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Cattle Monitoring Platform API",
    description="AI/ML-powered cattle monitoring and disease prediction system",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(predictions.router, prefix="/api/predictions", tags=["predictions"])
app.include_router(data_upload.router, prefix="/api/data", tags=["data"])
app.include_router(cattle_management.router, prefix="/api/cattle", tags=["cattle"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Cattle Monitoring Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "cattle-monitoring-api"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
