"""
Improved FastAPI server for Image/Video Leak Detection System
Fixed for Windows compatibility with proper error handling
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
from pydantic import BaseModel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Set up Windows-specific event loop policy
if sys.platform == "win32":
    try:
        # Use WindowsProactorEventLoopPolicy for better Windows compatibility
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    except AttributeError:
        # Fallback for older Python versions
        pass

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
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API requests/responses
class UserRegistration(BaseModel):
    user_id: str
    email: Optional[str] = None

class ScanRequest(BaseModel):
    user_id: str
    platforms: List[str] = ["all"]
    continuous_monitoring: bool = False

# Global variable to track server status
server_status = {
    "initialized": False,
    "start_time": None,
    "mode": "development"
}

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    global server_status
    import datetime
    server_status["start_time"] = datetime.datetime.now()
    server_status["initialized"] = True
    logger.info("✅ Server initialized successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown"""
    logger.info("🔄 Server shutting down...")

# API Endpoints

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Image/Video Leak Detection System", 
        "status": "operational",
        "version": "1.0.0",
        "server_status": server_status
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "server_status": server_status,
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/health",
            "register": "/api/v1/register",
            "upload": "/api/v1/upload-protected-images",
            "system_status": "/api/v1/system/status"
        }
    }

@app.post("/api/v1/register")
async def register_user(registration: UserRegistration):
    """Register a new user for leak detection services"""
    try:
        logger.info(f"Registering user: {registration.user_id}")
        return {
            "message": f"User {registration.user_id} registered successfully",
            "user_id": registration.user_id,
            "status": "registered"
        }
    except Exception as e:
        logger.error(f"Error registering user: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/upload-protected-images")
async def upload_protected_images(
    user_id: str = Form(...),
    files: List[UploadFile] = File(...)
):
    """
    Upload images/videos that the user wants to protect.
    Development version - processes files but doesn't perform full analysis yet.
    """
    try:
        logger.info(f"Processing {len(files)} files for user {user_id}")
        
        processed_files = []
        for file in files:
            # Basic file validation
            if not file.content_type.startswith(('image/', 'video/')):
                raise HTTPException(
                    status_code=400, 
                    detail=f"Invalid file type: {file.content_type}"
                )
            
            content = await file.read()
            processed_files.append({
                'filename': file.filename,
                'size': len(content),
                'content_type': file.content_type,
                'status': 'processed'
            })
            
            logger.info(f"Processed file: {file.filename} ({len(content)} bytes)")
        
        return {
            "message": f"Successfully processed {len(files)} files for user {user_id}",
            "user_id": user_id,
            "files": processed_files,
            "next_steps": "Files are ready for leak detection scanning"
        }
    except Exception as e:
        logger.error(f"Error processing files: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/scan")
async def start_scan(scan_request: ScanRequest):
    """
    Start scanning for leaked images across platforms.
    Development version - returns mock scan data.
    """
    try:
        logger.info(f"Starting scan for user {scan_request.user_id}")
        
        import uuid
        scan_id = str(uuid.uuid4())
        
        return {
            "scan_id": scan_id,
            "user_id": scan_request.user_id,
            "status": "started",
            "platforms": scan_request.platforms,
            "message": "Scan initiated successfully",
            "estimated_time": "5-10 minutes"
        }
    except Exception as e:
        logger.error(f"Error starting scan: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/scan/{scan_id}/results")
async def get_scan_results(scan_id: str):
    """
    Get results from a completed scan.
    Development version - returns mock results.
    """
    try:
        logger.info(f"Getting results for scan {scan_id}")
        
        return {
            "scan_id": scan_id,
            "status": "completed",
            "matches_found": 0,
            "message": "No unauthorized sharing detected",
            "platforms_scanned": ["reddit", "youtube", "public_forums"],
            "scan_completed_at": "2024-01-02T08:00:00Z"
        }
    except Exception as e:
        logger.error(f"Error getting scan results: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/system/status")
async def get_system_status():
    """Get complete system status"""
    try:
        return {
            "system_status": "healthy",
            "mode": "development",
            "server_status": server_status,
            "services": {
                "api_server": "operational",
                "database": "not_configured",
                "ai_services": "not_configured",
                "search_engines": "not_configured"
            },
            "configuration_needed": [
                "API keys for AI services",
                "Search engine API keys",
                "Database configuration"
            ]
        }
    except Exception as e:
        logger.error(f"Error getting system status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

def main():
    """Main function to start the server"""
    try:
        logger.info("🚀 Starting Image/Video Leak Detection Server...")
        
        # Create necessary directories
        os.makedirs("assets/uploads", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        
        # Start the server
        uvicorn.run(
            "server:app",
            host="127.0.0.1",
            port=8000,
            reload=False,  # Disable reload for stability
            log_level="info",
            access_log=True
        )
    except Exception as e:
        logger.error(f"❌ Failed to start server: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()