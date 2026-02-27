# 🚀 Quick Start Guide - Cattle Monitoring Platform

## ✅ Prerequisites Check
- Python 3.8+ ✅ (You have Python 3.13.5)
- Node.js 16+ ✅ (You have Node.js 22.18.0)

## 🎯 Step-by-Step Startup

### Method 1: Using Batch Files (Easiest)

1. **Double-click `start_backend.bat`** - This will start the backend server
2. **Double-click `start_frontend.bat`** - This will start the frontend server
3. **Open your browser** and go to http://localhost:3000

### Method 2: Manual Commands

#### Terminal 1 - Backend Server:
```bash
cd backend
venv\Scripts\activate.bat
python run_server.py
```

#### Terminal 2 - Frontend Server:
```bash
cd frontend
npm start
```

## 🌐 Access Points

- **Main Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 🔧 Troubleshooting

### If Backend Won't Start:
1. Make sure you're in the `backend` directory
2. Activate virtual environment: `venv\Scripts\activate.bat`
3. Run: `python run_server.py`

### If Frontend Won't Start:
1. Make sure you're in the `frontend` directory
2. Run: `npm start`

### If You Get "Port Already in Use" Error:
- Backend (port 8000): Press Ctrl+C to stop, then restart
- Frontend (port 3000): Press Ctrl+C to stop, then restart

## 📊 What You'll See

1. **Dashboard**: Real-time cattle monitoring with charts
2. **Cattle Management**: View and manage individual cattle
3. **AI Predictions**: Milk yield forecasting and disease detection
4. **Data Upload**: Upload CSV/Excel files
5. **Reports**: Generate and download reports

## 🎉 Success Indicators

- Backend: "Application startup complete" message
- Frontend: "webpack compiled successfully" message
- Browser: Beautiful dashboard loads at http://localhost:3000

## 🆘 Need Help?

If you encounter any issues:
1. Check that both servers are running
2. Verify you're in the correct directories
3. Make sure ports 3000 and 8000 are not blocked
4. Check the terminal output for error messages

Your platform is ready to demo! 🏆
