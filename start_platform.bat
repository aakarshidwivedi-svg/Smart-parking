@echo off
echo ========================================================
echo  ParkFlow: Smart Parking Management Platform & OS Engine
echo ========================================================
echo.
echo Starting FastAPI Backend (Port 8000)...
start "ParkFlow Backend" cmd /k "python backend/run.py"

echo.
echo Starting Vite React Frontend (Port 5173)...
start "ParkFlow Frontend" cmd /k "npm --prefix frontend run dev"

echo.
echo Platform launched successfully!
echo - Web App: http://localhost:5173
echo - Backend API & Swagger: http://localhost:8000/docs
echo - Live WebSocket: ws://localhost:8000/ws/live
echo.
echo Demo Accounts:
echo - Customer: rahul.sharma@gmail.com / Customer@123
echo - Admin: admin@parkflow.in / Admin@123
echo.
pause
