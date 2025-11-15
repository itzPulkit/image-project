# Image/Video Leak Detection System - Server Startup Script
# PowerShell version for better Windows compatibility

Write-Host "🚀 Starting Image/Video Leak Detection System..." -ForegroundColor Green

# Function to start backend server
function Start-Backend {
    Write-Host "🔧 Starting Backend Server (Port 8000)..." -ForegroundColor Yellow
    
    $backendPath = "C:\Users\Asus\Documents\image-project\backend"
    
    # Start backend in new PowerShell window
    Start-Process PowerShell -ArgumentList @(
        "-NoExit",
        "-Command", 
        "cd '$backendPath'; python server.py"
    ) -WindowStyle Normal
    
    Write-Host "✅ Backend server starting..." -ForegroundColor Green
}

# Function to start frontend server  
function Start-Frontend {
    Write-Host "🎨 Starting Frontend Server (Port 3000)..." -ForegroundColor Yellow
    
    $frontendPath = "C:\Users\Asus\Documents\image-project\frontend"
    
    # Start frontend in new PowerShell window
    Start-Process PowerShell -ArgumentList @(
        "-NoExit",
        "-Command",
        "cd '$frontendPath'; npm start"
    ) -WindowStyle Normal
    
    Write-Host "✅ Frontend server starting..." -ForegroundColor Green
}

# Start both servers
Start-Backend
Start-Sleep -Seconds 3
Start-Frontend

Write-Host ""
Write-Host "🎉 Both servers are starting!" -ForegroundColor Green
Write-Host "📊 Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "🌐 Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 Tip: Look for camera permission request in your browser!" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")