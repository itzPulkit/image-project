@echo off
echo Starting Image/Video Leak Detection System...

echo.
echo Starting Backend Server (Port 8000)...
start "Backend Server" cmd /k "cd /d C:\Users\Asus\Documents\image-project\backend && python server.py"

timeout /t 3

echo.
echo Starting Frontend Server (Port 3000)...  
start "Frontend Server" cmd /k "cd /d C:\Users\Asus\Documents\image-project\frontend && npm start"

echo.
echo Both servers are starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo.
pause