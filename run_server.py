#!/usr/bin/env python3
"""
Script to run the Cattle Monitoring Platform backend server
"""
import sys
import os
import subprocess
from pathlib import Path

def main():
    # Add the app directory to Python path
    app_dir = Path(__file__).parent / "app"
    sys.path.insert(0, str(app_dir))
    
    # Import and run the seeding script first
    print("🌱 Seeding database with synthetic data...")
    try:
        from core.seed_data import seed_database
        seed_database()
        print("✅ Database seeded successfully!")
    except Exception as e:
        print(f"⚠️  Database seeding failed: {e}")
        print("Continuing with empty database...")
    
    # Run the FastAPI server
    print("🚀 Starting FastAPI server...")
    try:
        import uvicorn
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            reload_dirs=[str(app_dir)]
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Server failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
