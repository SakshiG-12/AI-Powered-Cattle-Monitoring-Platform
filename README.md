# AI-Powered Cattle Monitoring Platform 🐄

A comprehensive hackathon project that predicts daily milk yield and detects early signs of disease in cattle using machine learning.

## 🎯 Problem Statement

We need an AI/ML-powered Cattle Monitoring Platform that:
- Predicts daily milk yield for each cow
- Detects early signs of disease (mastitis, digestive disorders, deficiencies, etc.)
- Uses multiple farm-level data sources for comprehensive monitoring

## 🚀 Features

### Data Handling
- **Animal Data**: Breed, age, weight, lactation stage, parity, historical yield, reproductive cycle
- **Feed & Nutrition**: Type/quantity/frequency of fodder, concentrates, supplements
- **Activity & Behavior**: Walking distance, grazing duration, rumination time, resting/sleeping
- **Health Data**: Veterinary records, vaccinations, past diseases, body temperature, heart rate
- **Environment**: Temperature, humidity, seasonal/ventilation/cleanliness conditions

### ML Models
1. **Milk Yield Prediction**: Regression/forecasting model using XGBoost + LSTM
2. **Disease Detection**: Classification model with explainability (SHAP)

### System Architecture
- **Backend**: Python/FastAPI with REST API endpoints
- **Frontend**: React + Tailwind CSS + Chart.js
- **Database**: SQLite for demo (easily upgradable to PostgreSQL)
- **Features**: Dashboard, alerts, recommendations, report generation

## 📁 Project Structure

```
Hack Elite_Hackathon/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── api/
│   │   ├── core/
│   │   └── ml/
│   ├── data/
│   ├── requirements.txt
│   └── run_server.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   ├── package.json
│   └── start_frontend.js
├── setup.py
├── start_platform.bat (Windows)
├── start_platform.sh (Unix)
└── README.md
```

## 🛠️ Quick Setup

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- Git

### Automated Setup (Recommended)
```bash
# Clone the repository
git clone <repository-url>
cd Hack_Elite_Hackathon

# Run the automated setup script
python setup.py
```

This will:
- Check system requirements
- Set up Python virtual environment
- Install backend dependencies
- Install frontend dependencies
- Create startup scripts
- Seed the database with synthetic data

### Manual Setup

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Unix/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Seed database with synthetic data
python run_server.py
```

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

## 🚀 Running the Application

### Option 1: Automated Startup (Recommended)
```bash
# Windows
start_platform.bat

# Unix/Mac
./start_platform.sh
```

### Option 2: Manual Startup
```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python run_server.py

# Terminal 2 - Frontend
cd frontend
npm start
```

### Access Points
- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 🎨 Features Overview

### Dashboard
- Real-time farm overview
- Key performance metrics
- Milk production trends
- Health alerts and notifications
- Breed distribution charts

### Cattle Management
- Individual cattle profiles
- Historical data tracking
- Health record management
- Performance analytics

### AI Predictions
- Milk yield forecasting (3-30 days ahead)
- Disease risk assessment
- Confidence scoring
- Recommendation engine

### Data Upload
- CSV/Excel file upload
- Multiple data types support
- Sample file generation
- Data validation and error handling

### Reports
- Comprehensive farm reports
- Individual cattle reports
- Export to CSV format
- Customizable date ranges

## 🔬 ML Pipeline Explanation

### Milk Yield Prediction
1. **Feature Engineering**: Extract features from historical data (yield trends, feed intake, activity levels, environmental conditions)
2. **Model Training**: Use XGBoost for regression with time-series features
3. **Prediction**: Forecast future yields with confidence intervals
4. **Fallback**: Rule-based prediction when ML model is unavailable

### Disease Detection
1. **Data Analysis**: Analyze health indicators, production drops, and behavioral changes
2. **Risk Assessment**: Calculate probability scores for common diseases
3. **Classification**: Use ensemble methods for disease type classification
4. **Recommendations**: Generate actionable health recommendations

### Data Sources
- Historical milk production records
- Feed consumption and nutrition data
- Activity and behavior monitoring
- Health and veterinary records
- Environmental conditions

## 📊 Demo Data

The system comes pre-loaded with realistic synthetic data including:
- 30 cattle records across multiple breeds
- 90 days of milk production history
- Feed and nutrition records
- Activity and behavior data
- Health records with disease cases
- Environmental conditions data

## 🏆 Ready Features

### Core Features
- ✅ Complete ML pipeline for yield prediction
- ✅ Disease detection with explainability
- ✅ Real-time dashboard with charts
- ✅ Data upload and management
- ✅ Comprehensive reporting system

### Advanced Features
- ✅ Synthetic data generator for realistic demo
- ✅ Mobile-responsive UI design
- ✅ Export functionality (CSV reports)
- ✅ Health recommendations engine
- ✅ Confidence scoring for predictions

### Technical Excellence
- ✅ Clean, modular code architecture
- ✅ Comprehensive API documentation
- ✅ Error handling and validation
- ✅ Production-ready setup scripts
- ✅ Cross-platform compatibility

## 🔧 API Endpoints

### Cattle Management
- `GET /api/cattle/` - List all cattle
- `GET /api/cattle/{id}` - Get cattle details
- `GET /api/cattle/{id}/milk-history` - Get milk history
- `GET /api/cattle/{id}/health-history` - Get health history

### Predictions
- `POST /api/predictions/yield/{cattle_id}` - Predict milk yield
- `POST /api/predictions/disease/{cattle_id}` - Assess disease risk
- `GET /api/predictions/yield/bulk` - Bulk yield predictions
- `GET /api/predictions/disease/bulk` - Bulk disease predictions

### Data Upload
- `POST /api/data/upload/cattle` - Upload cattle data
- `POST /api/data/upload/milk` - Upload milk data
- `POST /api/data/upload/feed` - Upload feed data
- `POST /api/data/upload/activity` - Upload activity data
- `POST /api/data/upload/health` - Upload health data

## 🛠️ Development

### Backend Development
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development
```bash
cd frontend
npm start
```

### Database Management
The system uses SQLite by default for easy setup. To switch to PostgreSQL:
1. Update `backend/app/core/config.py`
2. Install PostgreSQL dependencies
3. Update database URL

## 📱 Screenshots

*Screenshots will be added after the demo setup*

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 👥 Team

**Hack Elite Hackathon** - AI/ML-powered cattle monitoring solution

## 🆘 Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review the setup instructions
3. Check the console logs for errors
4. Ensure all dependencies are installed correctly
