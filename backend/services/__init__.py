"""
Image/Video Leak Detection System - Service Integration
Initializes and coordinates all system components for the complete 10-step pipeline
"""

import logging
from typing import Dict, Any
import asyncio

# Import all services - simplified for MVP
from .simple_ingestion import simple_ingestion_service as ingestion_service
from .mock_services import (
    mock_face_detection_service as face_detection_service,
    mock_feature_extraction_service as feature_extraction_service,
    mock_vector_index_service as vector_index_service,
    mock_crawling_service as crawling_service,
    create_mock_leak_detection_service as create_leak_detection_service
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SystemStatus:
    """System status and health monitoring"""
    
    def __init__(self):
        self.services = {}
        self.initialized = False
    
    def register_service(self, name: str, service: Any, status: str = "initialized"):
        """Register a service with the system"""
        self.services[name] = {
            'service': service,
            'status': status,
            'last_health_check': None
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform system health check"""
        health_status = {
            'system_status': 'healthy',
            'services': {},
            'statistics': {}
        }
        
        try:
            # Check vector index statistics
            index_stats = await vector_index_service.get_index_stats()
            health_status['statistics']['vector_index'] = {
                'total_images': index_stats.total_images,
                'total_face_embeddings': index_stats.total_face_embeddings,
                'total_clip_embeddings': index_stats.total_clip_embeddings,
                'index_size_bytes': index_stats.index_size_bytes
            }
            
            # Check crawling service
            crawl_stats = crawling_service.get_crawl_statistics()
            health_status['statistics']['crawling'] = crawl_stats
            
            # Service status
            for service_name, service_info in self.services.items():
                health_status['services'][service_name] = service_info['status']
                
        except Exception as e:
            logger.error(f"Error during health check: {str(e)}")
            health_status['system_status'] = 'degraded'
            health_status['error'] = str(e)
        
        return health_status


class LeakDetectionSystem:
    """Main system orchestrator for the complete leak detection pipeline"""
    
    def __init__(self):
        self.status = SystemStatus()
        self.leak_detection_service = None
        
        # Service initialization order matters
        self._initialize_services()
    
    def _initialize_services(self):
        """Initialize all services in correct dependency order"""
        try:
            logger.info("Initializing Image/Video Leak Detection System...")
            
            # Step 1: Ingestion Service
            self.status.register_service("ingestion", ingestion_service)
            logger.info("✓ Step 1: Ingestion service initialized")
            
            # Step 2: Face Detection Service  
            self.status.register_service("face_detection", face_detection_service)
            logger.info("✓ Step 2: Face detection service initialized")
            
            # Step 3: Feature Extraction Service
            self.status.register_service("feature_extraction", feature_extraction_service)
            logger.info("✓ Step 3: Feature extraction service initialized")
            
            # Step 4: Vector Indexing Service
            self.status.register_service("vector_indexing", vector_index_service)
            logger.info("✓ Step 4: Vector indexing service initialized")
            
            # Step 5: Crawling Service
            self.status.register_service("crawling", crawling_service)
            logger.info("✓ Step 5: Web crawling service initialized")
            
            # Steps 6-10: Leak Detection Service (combines matching, verification, scoring, reporting, monitoring)
            self.leak_detection_service = create_leak_detection_service(
                vector_index_service,
                feature_extraction_service, 
                crawling_service
            )
            self.status.register_service("leak_detection", self.leak_detection_service)
            logger.info("✓ Steps 6-10: Leak detection pipeline initialized")
            
            self.status.initialized = True
            logger.info("🎉 All services successfully initialized!")
            
        except Exception as e:
            logger.error(f"Error initializing services: {str(e)}")
            raise
    
    async def process_user_upload(self, user_id: str, files: list) -> Dict[str, Any]:
        """Complete pipeline for processing user uploads (Steps 1-4)"""
        
        results = {
            'user_id': user_id,
            'processed_files': [],
            'total_faces': 0,
            'total_features': 0,
            'errors': []
        }
        
        for file_data in files:
            try:
                filename = file_data['filename']
                content = file_data['content'] 
                content_type = file_data['content_type']
                
                logger.info(f"Processing upload: {filename} for user {user_id}")
                
                # Step 1: Ingest and canonicalize
                media_file = await ingestion_service.process_uploaded_file(
                    user_id, filename, content, content_type
                )
                
                # Step 2: Face detection (if image)
                if content_type.startswith('image/'):
                    import cv2
                    import numpy as np
                    
                    # Decode image
                    nparr = np.frombuffer(content, np.uint8)
                    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                    
                    if image is not None:
                        # Detect faces
                        processed_image = await face_detection_service.detect_and_align_faces(
                            image, filename
                        )
                        
                        # Step 3: Extract features
                        features = await feature_extraction_service.extract_all_features(
                            image, filename, processed_image.faces
                        )
                        
                        # Step 4: Add to vector index
                        image_record_id = await vector_index_service.add_image_features(
                            user_id, filename, features, media_file.original_hash
                        )
                        
                        results['processed_files'].append({
                            'filename': filename,
                            'media_file_id': image_record_id,
                            'faces_detected': len(processed_image.faces),
                            'features_extracted': len(features.face_embeddings),
                            'has_clip_embedding': features.clip_embedding is not None,
                            'status': 'success'
                        })
                        
                        results['total_faces'] += len(processed_image.faces)
                        results['total_features'] += len(features.face_embeddings)
                
            except Exception as e:
                error_msg = f"Error processing {filename}: {str(e)}"
                logger.error(error_msg)
                results['errors'].append(error_msg)
        
        return results
    
    async def start_leak_scan(self, user_id: str, platforms: list = None) -> Dict[str, Any]:
        """Start a complete leak detection scan (Steps 5-10)"""
        
        if not self.leak_detection_service:
            raise RuntimeError("Leak detection service not initialized")
        
        # Start scan
        scan_job = await self.leak_detection_service.start_scan(
            user_id=user_id,
            platforms=platforms or ['reddit', 'youtube'],
            continuous_monitoring=False
        )
        
        return {
            'scan_id': scan_job.job_id,
            'user_id': scan_job.user_id,
            'status': scan_job.status,
            'platforms': scan_job.platforms,
            'started_at': scan_job.started_at.isoformat() if scan_job.started_at else None
        }
    
    async def get_scan_progress(self, scan_id: str) -> Dict[str, Any]:
        """Get scan progress and results"""
        
        scan_job = await self.leak_detection_service.get_scan_results(scan_id)
        
        if not scan_job:
            raise ValueError(f"Scan {scan_id} not found")
        
        return {
            'scan_id': scan_job.job_id,
            'status': scan_job.status,
            'progress': scan_job.get_progress(),
            'total_images_found': scan_job.total_images_found,
            'images_processed': scan_job.images_processed,
            'matches_found': scan_job.matches_found,
            'matches': [
                {
                    'source_url': match.source_url,
                    'platform': match.platform,
                    'confidence_score': match.confidence_score,
                    'risk_level': match.risk_level.value,
                    'signals_count': len(match.signals),
                    'found_at': match.found_at.isoformat()
                }
                for match in scan_job.matches
            ],
            'started_at': scan_job.started_at.isoformat() if scan_job.started_at else None,
            'completed_at': scan_job.completed_at.isoformat() if scan_job.completed_at else None
        }
    
    async def generate_report(self, user_id: str, match_urls: list) -> Dict[str, Any]:
        """Generate removal report for matches"""
        
        report_data = await self.leak_detection_service.generate_removal_report(
            user_id, match_urls
        )
        
        return report_data
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get complete system status"""
        return await self.status.health_check()


# Initialize the global system instance
system = LeakDetectionSystem()

# Export services for use in FastAPI endpoints
__all__ = [
    'system',
    'ingestion_service',
    'face_detection_service', 
    'feature_extraction_service',
    'vector_index_service',
    'crawling_service'
]