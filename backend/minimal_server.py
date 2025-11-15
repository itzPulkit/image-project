"""
Minimal FastAPI server for Image/Video Leak Detection System
Starts without full service initialization to debug startup issues
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
from pydantic import BaseModel

app = FastAPI(
    title="Image/Video Leak Detection API - Minimal",
    description="Minimal server for debugging",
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

# API Endpoints

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Image/Video Leak Detection System - Minimal Version", 
        "status": "operational",
        "version": "1.0.0"
    }

@app.post("/api/v1/register")
async def register_user(registration: UserRegistration):
    """Register a new user for leak detection services"""
    try:
        return {"message": f"User {registration.user_id} registered successfully (minimal mode)"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/upload-protected-images")
async def upload_protected_images(
    user_id: str = Form(...),
    files: List[UploadFile] = File(...)
):
    """
    Upload images/videos that the user wants to protect.
    Minimal implementation for testing.
    """
    try:
        processed_files = []
        for file in files:
            # Basic file validation
            if not file.content_type.startswith(('image/', 'video/')):
                raise HTTPException(status_code=400, detail=f"Invalid file type: {file.content_type}")
            
            content = await file.read()
            processed_files.append({
                'filename': file.filename,
                'size': len(content),
                'content_type': file.content_type,
                'status': 'received'
            })
        
        return {
            "message": f"Successfully received {len(files)} files for user {user_id}",
            "files": processed_files
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/system/status")
async def get_system_status():
    """Get basic system status"""
    try:
        return {
            "system_status": "healthy",
            "mode": "minimal",
            "services": {
                "ingestion": "bypassed",
                "face_detection": "bypassed",
                "feature_extraction": "bypassed",
                "vector_indexing": "bypassed",
                "crawling": "bypassed",
                "leak_detection": "bypassed"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import asyncio
    import sys
    
    # Set up Windows-specific event loop policy if needed
    if sys.platform == "win32":
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        except AttributeError:
            pass  # Not available in older Python versions
    
    uvicorn.run(
        "minimal_server:app",
        host="127.0.0.1",
        port=8000,
        reload=False,  # Disable reload for stability
        log_level="info",
        access_log=True
    )
