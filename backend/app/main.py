"""
Image/Video Leak Detection System - Main FastAPI Application
Hackathon MVP for detecting unauthorized sharing of private images/videos
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
from pydantic import BaseModel
import os
from pathlib import Path

# Import our integrated system  
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services import system

app = FastAPI(
    title="Image/Video Leak Detection API",
    description="AI-powered system to detect unauthorized sharing of private images and videos",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API requests/responses
class UserRegistration(BaseModel):
    user_id: str
    email: Optional[str] = None

class MatchResult(BaseModel):
    url: str
    platform: str
    confidence_score: float
    risk_level: str  # Critical, High, Normal, Info
    thumbnail_url: Optional[str] = None
    found_at: str
    evidence: dict

class ScanRequest(BaseModel):
    user_id: str
    platforms: List[str] = ["all"]
    continuous_monitoring: bool = False

# API Endpoints

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Image/Video Leak Detection System", 
        "status": "operational",
        "version": "1.0.0"
    }

@app.post("/api/v1/register")
async def register_user(registration: UserRegistration):
    """Register a new user for leak detection services"""
    try:
        # TODO: Implement user registration logic
        return {"message": f"User {registration.user_id} registered successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/upload-protected-images")
async def upload_protected_images(
    user_id: str = Form(...),
    files: List[UploadFile] = File(...)
):
    """
    Upload images/videos that the user wants to protect.
    Implements Steps 1-4: Complete processing pipeline
    """
    try:
        # Prepare file data for processing
        file_data = []
        for file in files:
            # Basic file validation
            if not file.content_type.startswith(('image/', 'video/')):
                raise HTTPException(status_code=400, detail=f"Invalid file type: {file.content_type}")
            
            content = await file.read()
            file_data.append({
                'filename': file.filename,
                'content': content,
                'content_type': file.content_type
            })
        
        # Process through integrated system (Steps 1-4)
        results = await system.process_user_upload(user_id, file_data)
        
        return {
            "message": f"Successfully processed {len(files)} files for user {user_id}",
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/face-verification")
async def face_verification(
    user_id: str = Form(...),
    image: UploadFile = File(...)
):
    """
    Face authentication with liveness detection.
    Implements Step 0: Face auth + liveness
    """
    try:
        # TODO: Implement face verification
        # - MediaPipe face detection
        # - Liveness detection (blink, head turn)
        # - Generate face embeddings
        
        return {
            "verified": True,
            "liveness_score": 0.95,
            "face_quality": "high",
            "message": "Face verification successful"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/scan")
async def start_scan(scan_request: ScanRequest):
    """
    Start scanning for leaked images across platforms.
    Implements Steps 5-10: Complete leak detection pipeline
    """
    try:
        # Start scan through integrated system
        scan_data = await system.start_leak_scan(
            user_id=scan_request.user_id,
            platforms=scan_request.platforms if scan_request.platforms != ["all"] else None
        )
        
        return scan_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/scan/{scan_id}/results")
async def get_scan_results(scan_id: str):
    """
    Get results from a completed scan.
    Returns matches with risk categorization.
    """
    try:
        # Get results through integrated system
        results = await system.get_scan_progress(scan_id)
        return results
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/generate-removal-report")
async def generate_removal_report(
    user_id: str = Form(...),
    match_urls: List[str] = Form(...)
):
    """
    Generate removal request templates and evidence packages.
    Implements Step 9: Reporting & removal assistance
    """
    try:
        # Generate report through integrated system
        report_data = await system.generate_report(user_id, match_urls)
        return report_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/user/{user_id}/monitoring-status")
async def get_monitoring_status(user_id: str):
    """
    Get current monitoring status for a user.
    Implements Step 10: Monitoring & maintenance
    """
    try:
        # Get monitoring status (placeholder - would use monitoring service)
        return {
            "user_id": user_id,
            "monitoring_active": True,
            "last_scan": "2024-01-02T08:00:00Z",
            "next_scan": "2024-01-03T08:00:00Z",
            "protected_images": 5,
            "platforms_monitored": ["reddit", "youtube", "public_forums"],
            "total_matches_found": 1
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/system/status")
async def get_system_status():
    """
    Get complete system status and health metrics.
    """
    try:
        status = await system.get_system_status()
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )