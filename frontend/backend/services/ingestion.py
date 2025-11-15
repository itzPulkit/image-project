"""
Step 1: Ingestion Service - Simplified Version
Process and canonicalize uploaded images and videos
"""

import cv2
import numpy as np
import logging
import hashlib
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class MediaFile:
    """Processed media file container"""
    user_id: str
    filename: str
    original_hash: str
    content_type: str
    file_size: int
    processed_at: datetime
    is_video: bool = False
    frame_count: Optional[int] = None
    duration: Optional[float] = None


class IngestionService:
    """Service for ingesting and processing media files"""
    
    def __init__(self):
        self.storage_path = Path("assets/uploads")
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    async def process_uploaded_file(
        self, 
        user_id: str, 
        filename: str, 
        content: bytes,
        content_type: str
    ) -> MediaFile:
        """Process an uploaded file"""
        
        try:
            # Calculate file hash
            original_hash = hashlib.sha256(content).hexdigest()
            
            # Determine if it's a video
            is_video = content_type.startswith('video/')
            
            # Save file (optional - for demo purposes)
            file_path = self.storage_path / f"{user_id}_{original_hash}_{filename}"
            with open(file_path, 'wb') as f:
                f.write(content)
            
            # Basic processing
            frame_count = None
            duration = None
            
            if is_video:
                # For video files, we could extract frames here
                # This is simplified - in production you'd use FFmpeg
                frame_count = 0
                duration = 0.0
            
            media_file = MediaFile(
                user_id=user_id,
                filename=filename,
                original_hash=original_hash,
                content_type=content_type,
                file_size=len(content),
                processed_at=datetime.now(),
                is_video=is_video,
                frame_count=frame_count,
                duration=duration
            )
            
            logger.info(f"Processed file {filename} for user {user_id}")
            return media_file
            
        except Exception as e:
            logger.error(f"Error processing file {filename}: {str(e)}")
            raise


# Singleton instance
ingestion_service = IngestionService()