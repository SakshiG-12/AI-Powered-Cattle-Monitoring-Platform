@echo off
echo ========================================
echo 🐄 Cattle Monitoring Platform
echo ========================================
echo.
echo Starting the platform...
echo.
echo Backend will run on: http://localhost:8000
echo Frontend will run on: http://localhost:3000
echo.
echo Press Ctrl+C to stop both servers
echo.

REM Start backend in a new window
start "Cattle Monitoring Backend" cmd /k "cd backend && venv\Scripts\activate && python run_server.py"

REM Wait a moment for backend to start
timeout /t 5 /nobreak >nul

REM Start frontend in a new window
start "Cattle Monitoring Frontend" cmd /k "cd frontend && npm start"

echo.
echo ✅ Both servers are starting...
echo ✅ Backend: http://localhost:8000
echo ✅ Frontend: http://localhost:3000
echo ✅ API Docs: http://localhost:8000/docs
echo.
echo The platform is ready! 🎉
echo.
pause
