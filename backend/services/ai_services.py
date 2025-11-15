"""
Enhanced AI/ML Services using FREE APIs
Implements face detection, feature extraction using Hugging Face, Roboflow
"""

import asyncio
import aiohttp
import logging
import numpy as np
import cv2
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass
import json
import base64
import io
from PIL import Image

# Import configuration
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_ai_ml_credentials

logger = logging.getLogger(__name__)


@dataclass
class FaceEmbedding:
    """Face embedding with metadata"""
    embedding: np.ndarray
    confidence: float
    bbox: Tuple[int, int, int, int]  # x, y, width, height
    landmarks: Optional[Dict[str, Tuple[int, int]]] = None


@dataclass
class ImageFeatures:
    """Complete feature set for an image"""
    face_embeddings: List[FaceEmbedding]
    clip_embedding: Optional[np.ndarray] = None
    image_hash: Optional[str] = None
    objects_detected: Optional[List[Dict]] = None
    image_quality_score: float = 0.0


class HuggingFaceFaceService:
    """Face detection and embedding using Hugging Face Inference API (FREE)"""
    
    def __init__(self):
        self.credentials = get_ai_ml_credentials()['huggingface']
        self.api_url = "https://api-inference.huggingface.co/models"
        self.face_detection_model = "microsoft/DiT-base-finetuned-ade-512-512"  # Free model
        self.face_embedding_model = "sentence-transformers/clip-ViT-B-32"  # Free CLIP model
        
    async def detect_faces(self, image: np.ndarray) -> List[FaceEmbedding]:
        """Detect faces using Hugging Face API"""
        
        if not self.credentials['enabled']:
            logger.warning("Hugging Face API not configured")
            return []
        
        try:
            # Convert image to base64 for API
            _, buffer = cv2.imencode('.jpg', image)
            image_base64 = base64.b64encode(buffer).decode('utf-8')
            
            # Use a free face detection model
            headers = {
                "Authorization": f"Bearer {self.credentials['token']}",
                "Content-Type": "application/json"
            }
            
            # For face detection, we'll use a general object detection model
            # that can detect faces (free alternative)
            payload = {
                "inputs": image_base64
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.api_url}/facebook/detr-resnet-50"  # Free object detection
                async with session.post(url, headers=headers, json=payload) as response:
                    if response.status == 200:
                        results = await response.json()
                        
                        # Filter for face-like detections
                        faces = []
                        for detection in results:
                            if detection.get('label', '').lower() in ['person', 'face']:
                                bbox = detection.get('box', {})
                                confidence = detection.get('score', 0.0)
                                
                                if confidence > 0.5:  # Confidence threshold
                                    x = bbox.get('xmin', 0)
                                    y = bbox.get('ymin', 0) 
                                    w = bbox.get('xmax', 0) - x
                                    h = bbox.get('ymax', 0) - y
                                    
                                    # Generate a simple embedding (placeholder)
                                    # In production, this would use a proper face recognition model
                                    face_region = image[y:y+h, x:x+w]
                                    embedding = self._generate_face_embedding(face_region)
                                    
                                    faces.append(FaceEmbedding(
                                        embedding=embedding,
                                        confidence=confidence,
                                        bbox=(x, y, w, h)
                                    ))
                        
                        return faces
                    
                    elif response.status == 503:
                        logger.warning("Hugging Face model loading, trying fallback...")
                        return await self._fallback_face_detection(image)
                    else:
                        logger.error(f"Hugging Face API error: {response.status}")
                        return await self._fallback_face_detection(image)
        
        except Exception as e:
            logger.error(f"Error with Hugging Face face detection: {str(e)}")
            return await self._fallback_face_detection(image)
    
    async def _fallback_face_detection(self, image: np.ndarray) -> List[FaceEmbedding]:
        """Fallback face detection using OpenCV (always available)"""
        try:
            # Use OpenCV's built-in Haar cascade (free, always available)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            faces_detected = face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            faces = []
            for (x, y, w, h) in faces_detected:
                face_region = image[y:y+h, x:x+w]
                embedding = self._generate_face_embedding(face_region)
                
                faces.append(FaceEmbedding(
                    embedding=embedding,
                    confidence=0.8,  # Default confidence for OpenCV
                    bbox=(x, y, w, h)
                ))
            
            logger.info(f"Fallback face detection found {len(faces)} faces")
            return faces
            
        except Exception as e:
            logger.error(f"Fallback face detection error: {str(e)}")
            return []
    
    def _generate_face_embedding(self, face_region: np.ndarray) -> np.ndarray:
        """Generate a simple face embedding (placeholder implementation)"""
        try:
            # Simple histogram-based embedding as placeholder
            # In production, use proper face recognition models
            if face_region.size == 0:
                return np.zeros(128, dtype=np.float32)
            
            # Resize to standard size
            face_resized = cv2.resize(face_region, (64, 64))
            
            # Calculate color histograms as a simple embedding
            hist_b = cv2.calcHist([face_resized], [0], None, [32], [0, 256])
            hist_g = cv2.calcHist([face_resized], [1], None, [32], [0, 256])
            hist_r = cv2.calcHist([face_resized], [2], None, [32], [0, 256])
            
            # Combine histograms
            embedding = np.concatenate([hist_b.flatten(), hist_g.flatten(), hist_r.flatten(), 
                                      np.mean(face_resized, axis=(0,1))])
            
            # Normalize
            embedding = embedding / (np.linalg.norm(embedding) + 1e-8)
            
            return embedding.astype(np.float32)
            
        except Exception as e:
            logger.error(f"Error generating face embedding: {str(e)}")
            return np.zeros(128, dtype=np.float32)

    async def generate_clip_embedding(self, image: np.ndarray) -> Optional[np.ndarray]:
        """Generate CLIP embedding using Hugging Face API"""
        
        if not self.credentials['enabled']:
            return None
        
        try:
            # Convert image to PIL Image
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(image_rgb)
            
            # Convert to bytes
            byte_arr = io.BytesIO()
            pil_image.save(byte_arr, format='JPEG')
            image_bytes = byte_arr.getvalue()
            
            headers = {
                "Authorization": f"Bearer {self.credentials['token']}",
            }
            
            async with aiohttp.ClientSession() as session:
                url = f"{self.api_url}/sentence-transformers/clip-ViT-B-32"
                
                async with session.post(url, headers=headers, data=image_bytes) as response:
                    if response.status == 200:
                        embedding = await response.json()
                        # The response format may vary, adapt as needed
                        if isinstance(embedding, list):
                            return np.array(embedding, dtype=np.float32)
                        else:
                            logger.warning("Unexpected CLIP embedding format")
                            return None
                    else:
                        logger.error(f"CLIP embedding API error: {response.status}")
                        return None
        
        except Exception as e:
            logger.error(f"Error generating CLIP embedding: {str(e)}")
            return None


class RoboflowObjectDetection:
    """Object detection using Roboflow API (FREE: 1,000 predictions/month)"""
    
    def __init__(self):
        self.credentials = get_ai_ml_credentials()['roboflow']
        self.api_url = "https://detect.roboflow.com"
        
    async def detect_objects(self, image: np.ndarray) -> List[Dict]:
        """Detect objects in image using Roboflow API"""
        
        if not self.credentials['enabled']:
            logger.warning("Roboflow API not configured")
            return []
        
        try:
            # Encode image
            _, buffer = cv2.imencode('.jpg', image)
            image_base64 = base64.b64encode(buffer).decode('utf-8')
            
            # API request
            url = f"{self.api_url}/{self.credentials['project_name']}/1"
            params = {
                "api_key": self.credentials['api_key']
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, params=params, data=image_base64, 
                                      headers={"Content-Type": "application/x-www-form-urlencoded"}) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        
                        objects = []
                        for prediction in result.get('predictions', []):
                            objects.append({
                                'class': prediction.get('class', ''),
                                'confidence': prediction.get('confidence', 0.0),
                                'bbox': {
                                    'x': prediction.get('x', 0),
                                    'y': prediction.get('y', 0),
                                    'width': prediction.get('width', 0),
                                    'height': prediction.get('height', 0)
                                }
                            })
                        
                        return objects
                    
                    else:
                        logger.error(f"Roboflow API error: {response.status}")
                        return []
        
        except Exception as e:
            logger.error(f"Error with Roboflow object detection: {str(e)}")
            return []


class EnhancedFeatureExtractionService:
    """Combined feature extraction service using multiple FREE APIs"""
    
    def __init__(self):
        self.face_service = HuggingFaceFaceService()
        self.object_service = RoboflowObjectDetection()
    
    async def extract_all_features(self, image: np.ndarray, filename: str) -> ImageFeatures:
        """Extract comprehensive features from an image"""
        
        logger.info(f"Extracting features from {filename}")
        
        # Extract features in parallel
        face_task = self.face_service.detect_faces(image)
        clip_task = self.face_service.generate_clip_embedding(image)
        objects_task = self.object_service.detect_objects(image)
        
        # Wait for all tasks
        faces, clip_embedding, objects = await asyncio.gather(
            face_task, clip_task, objects_task, return_exceptions=True
        )
        
        # Handle exceptions
        if isinstance(faces, Exception):
            logger.error(f"Face detection failed: {faces}")
            faces = []
        
        if isinstance(clip_embedding, Exception):
            logger.error(f"CLIP embedding failed: {clip_embedding}")
            clip_embedding = None
            
        if isinstance(objects, Exception):
            logger.error(f"Object detection failed: {objects}")
            objects = []
        
        # Calculate image quality score
        quality_score = self._calculate_image_quality(image)
        
        # Generate perceptual hash
        image_hash = self._generate_perceptual_hash(image)
        
        features = ImageFeatures(
            face_embeddings=faces,
            clip_embedding=clip_embedding,
            image_hash=image_hash,
            objects_detected=objects,
            image_quality_score=quality_score
        )
        
        logger.info(f"Feature extraction complete: {len(faces)} faces, "
                   f"CLIP: {'✓' if clip_embedding is not None else '✗'}, "
                   f"Objects: {len(objects)}, Quality: {quality_score:.2f}")
        
        return features
    
    def _calculate_image_quality(self, image: np.ndarray) -> float:
        """Calculate a simple image quality score"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Calculate Laplacian variance (sharpness measure)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            # Normalize to 0-1 range (arbitrary scaling)
            quality_score = min(laplacian_var / 1000.0, 1.0)
            
            return quality_score
            
        except Exception as e:
            logger.error(f"Error calculating image quality: {str(e)}")
            return 0.0
    
    def _generate_perceptual_hash(self, image: np.ndarray) -> str:
        """Generate perceptual hash for image similarity"""
        try:
            # Simple perceptual hashing implementation
            resized = cv2.resize(image, (32, 32))
            gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
            
            # Calculate DCT
            dct = cv2.dct(gray.astype(np.float32))
            
            # Take top-left 8x8
            dct_low = dct[:8, :8]
            
            # Calculate median
            median = np.median(dct_low)
            
            # Generate hash
            hash_bits = dct_low > median
            hash_string = ''.join(['1' if bit else '0' for bit in hash_bits.flatten()])
            
            return hash_string
            
        except Exception as e:
            logger.error(f"Error generating perceptual hash: {str(e)}")
            return ""


# Global service instances
enhanced_face_service = HuggingFaceFaceService()
enhanced_feature_service = EnhancedFeatureExtractionService()
roboflow_service = RoboflowObjectDetection()