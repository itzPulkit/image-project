"""
Step 1: Image/Video Ingestion and Canonicalization Service
Handles upload, processing, and storage of protected user images/videos
"""

import os
import hashlib
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import asyncio

import cv2
import numpy as np
from PIL import Image
# import ffmpeg  # Not needed for MVP
# from cryptography.fernet import Fernet  # Simplified for demo
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MediaFile(BaseModel):
    """Model for uploaded media files"""
    user_id: str
    filename: str
    content_type: str
    file_size: int
    original_hash: str
    processed_at: datetime
    keyframes: Optional[List[str]] = None
    encryption_key: Optional[str] = None


class IngestionService:
    """Service for ingesting and canonicalizing protected images/videos"""
    
    def __init__(self, storage_path: str = "assets"):
        self.storage_path = Path(storage_path)
        self.images_path = self.storage_path / "images" / "uploaded"
        self.videos_path = self.storage_path / "videos" / "uploaded"
        self.keyframes_path = self.storage_path / "keyframes"
        
        # Create directories
        for path in [self.images_path, self.videos_path, self.keyframes_path]:
            path.mkdir(parents=True, exist_ok=True)
    
    def generate_encryption_key(self) -> str:
        """Generate encryption key for user data (simplified)"""
        return "demo_key_123"
    
    def encrypt_file_content(self, content: bytes, key: str) -> bytes:
        """Encrypt file content (simplified for demo)"""
        return content  # No encryption in demo
    
    def decrypt_file_content(self, encrypted_content: bytes, key: str) -> bytes:
        """Decrypt file content (simplified for demo)"""
        return encrypted_content  # No decryption in demo
    
    def calculate_file_hash(self, content: bytes) -> str:
        """Calculate SHA-256 hash of file content"""
        return hashlib.sha256(content).hexdigest()
    
    async def process_uploaded_file(
        self, 
        user_id: str, 
        filename: str, 
        content: bytes, 
        content_type: str
    ) -> MediaFile:
        """Process uploaded file (image or video)"""
        try:
            logger.info(f"Processing file {filename} for user {user_id}")
            
            # Calculate original hash
            original_hash = self.calculate_file_hash(content)
            
            # Generate encryption key
            encryption_key = self.generate_encryption_key()
            
            # Encrypt content
            encrypted_content = self.encrypt_file_content(content, encryption_key)
            
            # Determine file type and process accordingly
            if content_type.startswith('image/'):
                media_file = await self._process_image(
                    user_id, filename, encrypted_content, content_type, 
                    original_hash, encryption_key
                )
            elif content_type.startswith('video/'):
                media_file = await self._process_video(
                    user_id, filename, content, content_type, 
                    original_hash, encryption_key
                )
            else:
                raise ValueError(f"Unsupported content type: {content_type}")
            
            logger.info(f"Successfully processed {filename}")
            return media_file
            
        except Exception as e:
            logger.error(f"Error processing file {filename}: {str(e)}")
            raise
    
    async def _process_image(
        self, 
        user_id: str, 
        filename: str, 
        encrypted_content: bytes, 
        content_type: str,
        original_hash: str, 
        encryption_key: str
    ) -> MediaFile:
        """Process image file"""
        
        # Create user-specific directory
        user_images_path = self.images_path / user_id
        user_images_path.mkdir(exist_ok=True)
        
        # Save encrypted image
        safe_filename = self._create_safe_filename(filename, original_hash[:8])
        file_path = user_images_path / f"{safe_filename}.enc"
        
        with open(file_path, 'wb') as f:
            f.write(encrypted_content)
        
        # Create media file record
        media_file = MediaFile(
            user_id=user_id,
            filename=filename,
            content_type=content_type,
            file_size=len(encrypted_content),
            original_hash=original_hash,
            processed_at=datetime.now(),
            encryption_key=encryption_key
        )
        
        # Save metadata
        await self._save_metadata(user_id, safe_filename, media_file)
        
        return media_file
    
    async def _process_video(
        self, 
        user_id: str, 
        filename: str, 
        content: bytes, 
        content_type: str,
        original_hash: str, 
        encryption_key: str
    ) -> MediaFile:
        """Process video file and extract keyframes"""
        
        # Create user-specific directories
        user_videos_path = self.videos_path / user_id
        user_keyframes_path = self.keyframes_path / user_id
        user_videos_path.mkdir(exist_ok=True)
        user_keyframes_path.mkdir(exist_ok=True)
        
        # Create safe filename
        safe_filename = self._create_safe_filename(filename, original_hash[:8])
        
        # Save original video temporarily for processing
        temp_video_path = user_videos_path / f"temp_{safe_filename}"
        with open(temp_video_path, 'wb') as f:
            f.write(content)
        
        try:
            # Extract keyframes
            keyframes = await self._extract_keyframes(
                temp_video_path, user_keyframes_path, safe_filename
            )
            
            # Encrypt and save video
            encrypted_content = self.encrypt_file_content(content, encryption_key)
            encrypted_video_path = user_videos_path / f"{safe_filename}.enc"
            
            with open(encrypted_video_path, 'wb') as f:
                f.write(encrypted_content)
            
            # Create media file record
            media_file = MediaFile(
                user_id=user_id,
                filename=filename,
                content_type=content_type,
                file_size=len(encrypted_content),
                original_hash=original_hash,
                processed_at=datetime.now(),
                keyframes=keyframes,
                encryption_key=encryption_key
            )
            
            # Save metadata
            await self._save_metadata(user_id, safe_filename, media_file)
            
            return media_file
            
        finally:
            # Clean up temporary file
            if temp_video_path.exists():
                temp_video_path.unlink()
    
    async def _extract_keyframes(
        self, 
        video_path: Path, 
        output_path: Path, 
        base_filename: str,
        fps: float = 1.0
    ) -> List[str]:
        """Extract keyframes from video using OpenCV"""
        keyframes = []
        
        try:
            # Open video
            cap = cv2.VideoCapture(str(video_path))
            
            if not cap.isOpened():
                logger.error(f"Could not open video: {video_path}")
                return keyframes
            
            # Get video properties
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            video_fps = cap.get(cv2.CAP_PROP_FPS)
            
            # Calculate frame interval
            frame_interval = max(1, int(video_fps / fps))
            
            frame_count = 0
            keyframe_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Extract keyframe at intervals
                if frame_count % frame_interval == 0:
                    keyframe_filename = f"{base_filename}_keyframe_{keyframe_count:04d}.jpg"
                    keyframe_path = output_path / keyframe_filename
                    
                    # Save keyframe
                    cv2.imwrite(str(keyframe_path), frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    keyframes.append(keyframe_filename)
                    keyframe_count += 1
                
                frame_count += 1
            
            cap.release()
            logger.info(f"Extracted {len(keyframes)} keyframes from {video_path}")
            
        except Exception as e:
            logger.error(f"Error extracting keyframes: {str(e)}")
        
        return keyframes
    
    def _create_safe_filename(self, original_filename: str, hash_prefix: str) -> str:
        """Create a safe filename with hash prefix"""
        # Remove extension and create safe name
        name = Path(original_filename).stem
        safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_name = safe_name.replace(' ', '_')
        
        return f"{hash_prefix}_{safe_name}"
    
    async def _save_metadata(self, user_id: str, filename: str, media_file: MediaFile):
        """Save metadata for processed file"""
        metadata_path = self.storage_path / "metadata" / user_id
        metadata_path.mkdir(parents=True, exist_ok=True)
        
        metadata_file = metadata_path / f"{filename}.json"
        
        # Convert to dict and handle datetime serialization
        metadata = media_file.dict()
        metadata['processed_at'] = metadata['processed_at'].isoformat()
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    async def get_user_files(self, user_id: str) -> List[MediaFile]:
        """Get all processed files for a user"""
        metadata_path = self.storage_path / "metadata" / user_id
        files = []
        
        if not metadata_path.exists():
            return files
        
        for metadata_file in metadata_path.glob("*.json"):
            try:
                with open(metadata_file, 'r') as f:
                    data = json.load(f)
                
                # Convert datetime string back to datetime
                data['processed_at'] = datetime.fromisoformat(data['processed_at'])
                
                files.append(MediaFile(**data))
                
            except Exception as e:
                logger.error(f"Error loading metadata from {metadata_file}: {str(e)}")
        
        return files
    
    async def retrieve_file_content(self, user_id: str, filename: str) -> Optional[bytes]:
        """Retrieve and decrypt file content"""
        try:
            # Find metadata
            metadata_path = self.storage_path / "metadata" / user_id / f"{filename}.json"
            
            if not metadata_path.exists():
                return None
            
            # Load metadata
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            
            # Find encrypted file
            if metadata['content_type'].startswith('image/'):
                file_path = self.images_path / user_id / f"{filename}.enc"
            else:
                file_path = self.videos_path / user_id / f"{filename}.enc"
            
            if not file_path.exists():
                return None
            
            # Read and decrypt
            with open(file_path, 'rb') as f:
                encrypted_content = f.read()
            
            decrypted_content = self.decrypt_file_content(
                encrypted_content, 
                metadata['encryption_key']
            )
            
            return decrypted_content
            
        except Exception as e:
            logger.error(f"Error retrieving file content: {str(e)}")
            return None


# Singleton instance
ingestion_service = IngestionService()