"""
Mock Services for MVP Demo
Simplified implementations that work without heavy AI dependencies
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json
import uuid
import random

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    CRITICAL = "Critical"
    HIGH = "High" 
    NORMAL = "Normal"
    INFO = "Info"


@dataclass
class MockFeatures:
    """Mock feature extraction result"""
    image_path: str
    face_embeddings: List[Any] = None
    clip_embedding: Optional[Any] = None
    perceptual_hashes: Optional[Dict[str, str]] = None
    ocr_text: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    processing_timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.face_embeddings is None:
            self.face_embeddings = []
        if self.perceptual_hashes is None:
            self.perceptual_hashes = {}
        if self.processing_timestamp is None:
            self.processing_timestamp = datetime.now()


@dataclass
class MockMatch:
    """Mock leak match result"""
    image_id: int
    user_id: str
    source_url: str
    platform: str
    confidence_score: float
    risk_level: RiskLevel
    found_at: datetime
    verified: bool = False


@dataclass
class MockScanJob:
    """Mock scan job"""
    job_id: str
    user_id: str
    status: str
    platforms: List[str]
    total_images_found: int = 0
    images_processed: int = 0
    matches_found: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    matches: List[MockMatch] = None
    
    def __post_init__(self):
        if self.matches is None:
            self.matches = []
    
    def get_progress(self) -> float:
        if self.total_images_found == 0:
            return 0.0
        return (self.images_processed / self.total_images_found) * 100


class MockFaceDetectionService:
    """Mock face detection service"""
    
    async def detect_and_align_faces(self, image, image_path=""):
        """Mock face detection"""
        await asyncio.sleep(0.1)  # Simulate processing
        
        # Mock face detection result
        from collections import namedtuple
        ProcessedImage = namedtuple('ProcessedImage', ['image_path', 'original_shape', 'faces', 'full_image_crop', 'processing_metadata'])
        FaceDetection = namedtuple('FaceDetection', ['bbox', 'confidence', 'landmarks', 'aligned_face', 'detection_method'])
        
        # Mock detecting 1-3 faces
        num_faces = random.randint(0, 2)
        faces = []
        for i in range(num_faces):
            face = FaceDetection(
                bbox=(50 + i*100, 50, 100, 100),
                confidence=0.85 + random.random() * 0.1,
                landmarks=None,
                aligned_face=None,
                detection_method="mock"
            )
            faces.append(face)
        
        return ProcessedImage(
            image_path=image_path,
            original_shape=(480, 640),
            faces=faces,
            full_image_crop=image,
            processing_metadata={"mock": True}
        )


class MockFeatureExtractionService:
    """Mock feature extraction service"""
    
    async def extract_all_features(self, image, image_path="", face_detections=None):
        """Mock feature extraction"""
        await asyncio.sleep(0.2)  # Simulate processing
        
        return MockFeatures(
            image_path=image_path,
            face_embeddings=[f"face_embedding_{i}" for i in range(len(face_detections) if face_detections else 1)],
            clip_embedding="clip_embedding_mock",
            perceptual_hashes={"phash": "abcd1234", "ahash": "efgh5678"},
            ocr_text="Sample text from image",
            metadata={"mock": True}
        )


class MockVectorIndexService:
    """Mock vector indexing service"""
    
    def __init__(self):
        self.stored_images = {}
    
    async def add_image_features(self, user_id: str, image_path: str, features, image_hash: str) -> int:
        """Mock adding features to index"""
        image_id = len(self.stored_images) + 1
        self.stored_images[image_id] = {
            'user_id': user_id,
            'image_path': image_path,
            'features': features,
            'hash': image_hash
        }
        logger.info(f"Added mock features for {image_path}")
        return image_id
    
    async def get_index_stats(self):
        """Mock index statistics"""
        from collections import namedtuple
        IndexStats = namedtuple('IndexStats', ['total_images', 'total_face_embeddings', 'total_clip_embeddings', 'index_size_bytes'])
        return IndexStats(
            total_images=len(self.stored_images),
            total_face_embeddings=len(self.stored_images) * 2,
            total_clip_embeddings=len(self.stored_images),
            index_size_bytes=len(self.stored_images) * 1024
        )


class MockCrawlingService:
    """Mock crawling service"""
    
    def get_crawl_statistics(self) -> Dict[str, Any]:
        """Mock crawling statistics"""
        return {
            'available_platforms': ['reddit', 'youtube', 'public_forums'],
            'config': {
                'max_pages_per_site': 100,
                'delay_between_requests': 1.0,
                'respect_robots_txt': True
            },
            'user_agent': 'MockCrawler/1.0'
        }


class MockLeakDetectionService:
    """Mock leak detection service"""
    
    def __init__(self):
        self.active_scans = {}
    
    async def start_scan(self, user_id: str, platforms: List[str], continuous_monitoring: bool = False):
        """Start a mock scan"""
        scan_id = str(uuid.uuid4())
        
        scan_job = MockScanJob(
            job_id=scan_id,
            user_id=user_id,
            status="running",
            platforms=platforms,
            started_at=datetime.now()
        )
        
        self.active_scans[scan_id] = scan_job
        
        # Simulate scan progress
        asyncio.create_task(self._simulate_scan_progress(scan_id))
        
        return scan_job
    
    async def get_scan_results(self, scan_id: str):
        """Get mock scan results"""
        return self.active_scans.get(scan_id)
    
    async def generate_removal_report(self, user_id: str, match_urls: List[str]):
        """Generate mock removal report"""
        return {
            "report_id": str(uuid.uuid4()),
            "user_id": user_id,
            "matches_count": len(match_urls),
            "report_generated_at": datetime.now().isoformat(),
            "removal_templates": [
                {
                    "platform": "reddit",
                    "template": "Dear Reddit moderators, I am writing to request removal of my private image..."
                }
            ]
        }
    
    async def _simulate_scan_progress(self, scan_id: str):
        """Simulate scan progress"""
        scan = self.active_scans[scan_id]
        scan.total_images_found = random.randint(50, 200)
        
        # Simulate processing
        for i in range(scan.total_images_found):
            await asyncio.sleep(0.01)  # Fast simulation
            scan.images_processed = i + 1
            
            # Sometimes find matches
            if random.random() < 0.05:  # 5% chance
                match = MockMatch(
                    image_id=i,
                    user_id=scan.user_id,
                    source_url=f"https://example.com/image_{i}.jpg",
                    platform=random.choice(scan.platforms),
                    confidence_score=random.uniform(0.6, 0.95),
                    risk_level=random.choice(list(RiskLevel)),
                    found_at=datetime.now()
                )
                scan.matches.append(match)
                scan.matches_found = len(scan.matches)
        
        scan.status = "completed"
        scan.completed_at = datetime.now()


# Create mock service instances
mock_face_detection_service = MockFaceDetectionService()
mock_feature_extraction_service = MockFeatureExtractionService()
mock_vector_index_service = MockVectorIndexService()
mock_crawling_service = MockCrawlingService()


def create_mock_leak_detection_service(*args):
    """Factory function for leak detection service"""
    return MockLeakDetectionService()