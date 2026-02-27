@echo off
echo Starting Cattle Monitoring Backend...
cd backend
call venv\Scripts\activate.bat
python run_server.py
