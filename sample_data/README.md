# Sample Data Files for Cattle Monitoring Platform

This directory contains sample CSV files that can be uploaded to test the Cattle Monitoring Platform's data upload functionality.

## Available Data Files:

### 1. `cattle_data.csv`
**Purpose**: Upload new cattle records to the system
**Columns**:
- `tag_id`: Unique identification tag for each cow
- `breed`: Cattle breed (Holstein, Jersey, Guernsey, Ayrshire, Simmental)
- `birth_date`: Date of birth (YYYY-MM-DD format)
- `weight`: Current weight in kg
- `gender`: Gender (Female for dairy cows)
- `is_active`: Active status (True/False)

### 2. `milk_production_data.csv`
**Purpose**: Upload daily milk production records
**Columns**:
- `cattle_id`: Reference to cattle ID in the system
- `record_date`: Date of milk production (YYYY-MM-DD format)
- `morning_yield`: Morning milking yield in liters
- `evening_yield`: Evening milking yield in liters
- `total_daily_yield`: Total daily milk production in liters
- `lactation_stage`: Stage of lactation (Early, Peak, Mid, Late)
- `parity`: Number of calvings

### 3. `feed_nutrition_data.csv`
**Purpose**: Upload feed and nutrition records
**Columns**:
- `cattle_id`: Reference to cattle ID in the system
- `record_date`: Date of feeding (YYYY-MM-DD format)
- `feed_type`: Type of feed (Alfalfa Hay, Grass Hay, Silage, Concentrate Mix)
- `quantity_kg`: Amount of feed in kilograms
- `water_intake_liters`: Daily water consumption in liters
- `protein_content`: Protein content percentage
- `energy_content`: Energy content in Mcal/kg

### 4. `activity_behavior_data.csv`
**Purpose**: Upload activity and behavior monitoring data
**Columns**:
- `cattle_id`: Reference to cattle ID in the system
- `record_date`: Date of activity recording (YYYY-MM-DD format)
- `walking_distance_km`: Daily walking distance in kilometers
- `grazing_duration_hours`: Time spent grazing in hours
- `rumination_time_hours`: Time spent ruminating in hours
- `activity_level`: Activity level (Low, Moderate, High)
- `resting_hours`: Hours spent resting

### 5. `health_records_data.csv`
**Purpose**: Upload health monitoring and veterinary records
**Columns**:
- `cattle_id`: Reference to cattle ID in the system
- `record_date`: Date of health check (YYYY-MM-DD format)
- `body_temperature`: Body temperature in Celsius
- `heart_rate`: Heart rate in beats per minute
- `vaccination_status`: Vaccination status (Up to date, Pending, Overdue)
- `disease_diagnosed`: Any diagnosed diseases (None if healthy)
- `treatment_given`: Treatment administered
- `veterinarian_notes`: Additional notes from veterinarian

### 6. `environment_data.csv`
**Purpose**: Upload environmental conditions data
**Columns**:
- `record_date`: Date of environmental recording (YYYY-MM-DD format)
- `temperature_celsius`: Ambient temperature in Celsius
- `humidity_percent`: Relative humidity percentage
- `air_quality_index`: Air quality index (0-100)
- `wind_speed_kmh`: Wind speed in km/h
- `precipitation_mm`: Daily precipitation in millimeters
- `uv_index`: UV index (0-11)

## How to Use:

1. **Access the Platform**: Go to `http://localhost:3000`
2. **Navigate to Data Upload**: Click on "Data Upload" in the sidebar
3. **Select Data Type**: Choose the appropriate data type from the dropdown
4. **Upload File**: Select the corresponding CSV file from this directory
5. **Submit**: Click "Upload Data" to process the file

## Data Characteristics:

- **Realistic Values**: All data contains realistic values based on actual cattle farming practices
- **Correlated Data**: Data is designed to show realistic correlations between different metrics
- **Time Series**: Data spans multiple days to demonstrate trend analysis
- **Varied Scenarios**: Includes different cattle breeds, health conditions, and environmental factors

## Notes:

- Ensure the backend server is running before uploading data
- The system will validate data format and show any errors
- Uploaded data will be integrated with existing synthetic data
- Some cattle IDs may need to be adjusted based on your existing database

## For Hackathon Demo:

These files are perfect for demonstrating the platform's data upload capabilities and showing how the ML models respond to new data inputs.
