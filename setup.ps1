# Image/Video Leak Detection System Setup Script
# This script sets up the development environment

Write-Host "🚀 Setting up Image/Video Leak Detection System..." -ForegroundColor Green

# Function to check if command exists
function Test-Command($cmdname) {
    return [bool](Get-Command -Name $cmdname -ErrorAction SilentlyContinue)
}

# Check prerequisites
Write-Host "🔍 Checking prerequisites..." -ForegroundColor Yellow

if (-not (Test-Command python)) {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python from https://python.org" -ForegroundColor Red
    exit 1
}

if (-not (Test-Command npm)) {
    Write-Host "❌ Node.js/npm is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Node.js from https://nodejs.org" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Prerequisites check passed" -ForegroundColor Green

# Install backend dependencies
Write-Host "📦 Installing backend dependencies..." -ForegroundColor Yellow
Set-Location backend
try {
    pip install -r requirements.txt
    Write-Host "✅ Backend dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install backend dependencies" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
}
Set-Location ..

# Install frontend dependencies
Write-Host "📦 Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
try {
    npm install
    Write-Host "✅ Frontend dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install frontend dependencies" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
}
Set-Location ..

# Create necessary directories
Write-Host "📁 Creating necessary directories..." -ForegroundColor Yellow
$directories = @(
    "backend/logs",
    "backend/assets/uploads",
    "backend/tests"
)

foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "✅ Created directory: $dir" -ForegroundColor Green
    }
}

# Test backend server
Write-Host "🧪 Testing backend server..." -ForegroundColor Yellow
Set-Location backend
Start-Job -ScriptBlock { 
    Set-Location $using:PWD/backend
    python -m uvicorn server:app --host 127.0.0.1 --port 8000 
} -Name "TestBackend" | Out-Null

Start-Sleep -Seconds 5

try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -TimeoutSec 5
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Backend server test passed" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️ Backend server test failed (this might be normal if port is already in use)" -ForegroundColor Yellow
}

# Stop test server
Get-Job -Name "TestBackend" | Stop-Job | Out-Null
Get-Job -Name "TestBackend" | Remove-Job | Out-Null
Set-Location ..

Write-Host ""
Write-Host "🎉 Setup completed!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Next steps:" -ForegroundColor Cyan
Write-Host "1. Open VS Code" -ForegroundColor White
Write-Host "2. File > Open Workspace from File..." -ForegroundColor White
Write-Host "3. Select 'image-leak-detector.code-workspace'" -ForegroundColor White
Write-Host "4. Install recommended extensions when prompted" -ForegroundColor White
Write-Host "5. Press Ctrl+Shift+P and run 'Tasks: Run Task' > '🚀 Start Development Servers'" -ForegroundColor White
Write-Host ""
Write-Host "📖 For detailed instructions, see VS_CODE_GUIDE.md" -ForegroundColor Cyan
Write-Host ""
Write-Host "🌐 URLs:" -ForegroundColor Cyan
Write-Host "  Backend API: http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  API Docs: http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "  Frontend: http://127.0.0.1:3000" -ForegroundColor White