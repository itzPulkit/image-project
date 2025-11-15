# Download Face-API.js Models
# This script downloads the required model files for face detection

$modelsPath = "C:\Users\Asus\Documents\image-project\frontend\public\models"
$baseUrl = "https://raw.githubusercontent.com/justadudewhohacks/face-api.js/master/weights"

Write-Host "🔄 Downloading optimized face-api.js models..." -ForegroundColor Yellow

# Ensure models directory exists
if (!(Test-Path $modelsPath)) {
    New-Item -ItemType Directory -Path $modelsPath -Force
    Write-Host "📁 Created models directory" -ForegroundColor Green
}

# List of models to download (optimized set)
$models = @(
    "tiny_face_detector_model-weights_manifest.json",
    "tiny_face_detector_model-shard1",
    "face_landmark_68_model-weights_manifest.json", 
    "face_landmark_68_model-shard1",
    "face_expression_model-weights_manifest.json",
    "face_expression_model-shard1"
)

$completed = 0
$total = $models.Length

foreach ($model in $models) {
    $completed++
    $url = "$baseUrl/$model"
    $outputPath = Join-Path $modelsPath $model
    
    Write-Host "📦 [$completed/$total] Downloading $model..." -ForegroundColor Cyan
    
    try {
        Invoke-WebRequest -Uri $url -OutFile $outputPath -UseBasicParsing
        $fileSize = (Get-Item $outputPath).Length
        Write-Host "✅ Downloaded $model ($([math]::round($fileSize/1024, 2)) KB)" -ForegroundColor Green
    }
    catch {
        Write-Host "❌ Failed to download $model : $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "🎉 Model download complete!" -ForegroundColor Green
Write-Host "💡 Models are now ready for fast loading" -ForegroundColor Yellow

# Check downloaded files
Write-Host ""
Write-Host "Downloaded files:" -ForegroundColor Cyan
Get-ChildItem $modelsPath | ForEach-Object {
    $sizeKB = [math]::round($_.Length/1024, 2)
    Write-Host "   $($_.Name) - $sizeKB KB" -ForegroundColor White
}
