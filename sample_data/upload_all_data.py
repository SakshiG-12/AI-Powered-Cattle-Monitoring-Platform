#!/usr/bin/env python3
"""
Batch upload script for sample data files
This script uploads all sample data files to the Cattle Monitoring Platform
"""

import requests
import os
import json
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000/api"

# Data files mapping
DATA_FILES = {
    "cattle": "cattle_data.csv",
    "milk": "milk_production_data.csv", 
    "feed": "feed_nutrition_data.csv",
    "activity": "activity_behavior_data.csv",
    "health": "health_records_data.csv",
    "environment": "environment_data.csv"
}

def upload_file(file_path, data_type):
    """Upload a single CSV file to the API"""
    try:
        url = f"{BASE_URL}/data-upload/{data_type}"
        
        with open(file_path, 'rb') as file:
            files = {'file': (file_path.name, file, 'text/csv')}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            print(f"✅ Successfully uploaded {data_type} data")
            return True
        else:
            print(f"❌ Failed to upload {data_type} data: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error uploading {data_type} data: {str(e)}")
        return False

def check_server_health():
    """Check if the backend server is running"""
    try:
        response = requests.get(f"{BASE_URL.replace('/api', '')}/health")
        return response.status_code == 200
    except:
        return False

def main():
    """Main function to upload all sample data"""
    print("🚀 Starting batch upload of sample data...")
    
    # Check if server is running
    if not check_server_health():
        print("❌ Backend server is not running. Please start it first:")
        print("   cd backend")
        print("   venv\\Scripts\\activate")
        print("   python run_server.py")
        return
    
    print("✅ Backend server is running")
    
    # Get the directory of this script
    script_dir = Path(__file__).parent
    
    success_count = 0
    total_count = len(DATA_FILES)
    
    # Upload each data file
    for data_type, filename in DATA_FILES.items():
        file_path = script_dir / filename
        
        if not file_path.exists():
            print(f"❌ File not found: {filename}")
            continue
            
        print(f"📤 Uploading {data_type} data from {filename}...")
        
        if upload_file(file_path, data_type):
            success_count += 1
    
    # Summary
    print(f"\n📊 Upload Summary:")
    print(f"   Successfully uploaded: {success_count}/{total_count} files")
    
    if success_count == total_count:
        print("🎉 All data uploaded successfully!")
        print("   Visit http://localhost:3000 to see the updated data")
    else:
        print("⚠️  Some uploads failed. Check the error messages above.")

if __name__ == "__main__":
    main()
