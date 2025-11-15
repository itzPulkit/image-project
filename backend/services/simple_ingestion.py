"""
Simplified Ingestion Service - MVP Version
Process and canonicalize uploaded images without heavy dependencies
"""

import hashlib
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SimpleMediaFile:
    """Processed media file container"""
    user_id: str
    filename: str
    original_hash: str
    content_type: str
    file_size: int
    processed_at: datetime
    is_video: bool = False


class SimpleIngestionService:
    """Service for ingesting and processing media files - simplified version"""
    
    def __init__(self):
        self.storage_path = Path("assets/uploads")
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    async def process_uploaded_file(
        self, 
        user_id: str, 
        filename: str, 
        content: bytes,
        content_type: str
    ) -> SimpleMediaFile:
        """Process an uploaded file"""
        
        try:
            # Calculate file hash
            original_hash = hashlib.sha256(content).hexdigest()
            
            # Determine if it's a video
            is_video = content_type.startswith('video/')
            
            # Save file (for demo purposes)
            user_dir = self.storage_path / user_id
            user_dir.mkdir(exist_ok=True)
            
            file_path = user_dir / f"{original_hash[:8]}_{filename}"
            with open(file_path, 'wb') as f:
                f.write(content)
            
            media_file = SimpleMediaFile(
                user_id=user_id,
                filename=filename,
                original_hash=original_hash,
                content_type=content_type,
                file_size=len(content),
                processed_at=datetime.now(),
                is_video=is_video
            )
            
            logger.info(f"Processed file {filename} for user {user_id}")
            return media_file
            
        except Exception as e:
            logger.error(f"Error processing file {filename}: {str(e)}")
            raise


# Singleton instance
simple_ingestion_service = SimpleIngestionService()