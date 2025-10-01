"""
Step 3: Feature Extraction Pipeline
Extract face embeddings, CLIP embeddings, perceptual hashes, and OCR/metadata
"""

import cv2
import numpy as np
import logging
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import asyncio
from datetime import datetime

import face_recognition
import imagehash
from PIL import Image
import pytesseract
import torch
from transformers import CLIPProcessor, CLIPModel
from sentence_transformers import SentenceTransformer
import exifread

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ImageFeatures:
    """Container for all extracted features from an image"""
    image_path: str
    face_embeddings: List[np.ndarray]  # Multiple face embeddings
    clip_embedding: Optional[np.ndarray] = None
    perceptual_hashes: Optional[Dict[str, str]] = None  # Multiple hash types
    ocr_text: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    processing_timestamp: Optional[datetime] = None
    feature_extraction_metadata: Optional[Dict[str, Any]] = None


@dataclass
class FaceEmbedding:
    """Individual face embedding with metadata"""
    embedding: np.ndarray
    bbox: Tuple[int, int, int, int]
    confidence: float
    method: str  # 'face_recognition', 'insightface', etc.


class FeatureExtractionService:
    """Service for extracting multiple types of features from images"""
    
    def __init__(self):
        self.clip_model = None
        self.clip_processor = None
        self.sentence_transformer = None
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize all feature extraction models"""
        try:
            # Initialize CLIP model
            self.clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
            self.clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
            logger.info("CLIP model initialized")
            
            # Initialize sentence transformer for text embeddings
            self.sentence_transformer = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Sentence transformer initialized")
            
        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
    
    async def extract_all_features(
        self, 
        image: np.ndarray, 
        image_path: str = "",
        face_detections: Optional[List] = None
    ) -> ImageFeatures:
        """Extract all types of features from an image"""
        
        processing_start = datetime.now()
        feature_metadata = {
            "processing_start": processing_start.isoformat(),
            "image_shape": image.shape,
            "methods_used": []
        }
        
        # Convert to PIL Image for some operations
        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        
        # Extract face embeddings
        face_embeddings = []
        try:
            face_embeddings = await self._extract_face_embeddings(image, face_detections)
            feature_metadata["face_embeddings_count"] = len(face_embeddings)
            feature_metadata["methods_used"].append("face_recognition")
        except Exception as e:
            logger.error(f"Error extracting face embeddings: {str(e)}")
            feature_metadata["face_embeddings_error"] = str(e)
        
        # Extract CLIP embedding
        clip_embedding = None
        try:
            clip_embedding = await self._extract_clip_embedding(pil_image)
            feature_metadata["clip_embedding_shape"] = clip_embedding.shape if clip_embedding is not None else None
            feature_metadata["methods_used"].append("clip")
        except Exception as e:
            logger.error(f"Error extracting CLIP embedding: {str(e)}")
            feature_metadata["clip_error"] = str(e)
        
        # Extract perceptual hashes
        perceptual_hashes = None
        try:
            perceptual_hashes = await self._extract_perceptual_hashes(pil_image)
            feature_metadata["perceptual_hashes"] = list(perceptual_hashes.keys()) if perceptual_hashes else []
            feature_metadata["methods_used"].append("perceptual_hashes")
        except Exception as e:
            logger.error(f"Error extracting perceptual hashes: {str(e)}")
            feature_metadata["perceptual_hash_error"] = str(e)
        
        # Extract OCR text
        ocr_text = None
        try:
            ocr_text = await self._extract_ocr_text(image)
            feature_metadata["ocr_text_length"] = len(ocr_text) if ocr_text else 0
            feature_metadata["methods_used"].append("ocr")
        except Exception as e:
            logger.error(f"Error extracting OCR text: {str(e)}")
            feature_metadata["ocr_error"] = str(e)
        
        # Extract metadata
        metadata = None
        try:
            if image_path and Path(image_path).exists():
                metadata = await self._extract_metadata(image_path)
                feature_metadata["metadata_keys"] = list(metadata.keys()) if metadata else []
                feature_metadata["methods_used"].append("exif")
        except Exception as e:
            logger.error(f"Error extracting metadata: {str(e)}")
            feature_metadata["metadata_error"] = str(e)
        
        feature_metadata["processing_duration"] = (datetime.now() - processing_start).total_seconds()
        
        return ImageFeatures(
            image_path=image_path,
            face_embeddings=[emb.embedding for emb in face_embeddings],
            clip_embedding=clip_embedding,
            perceptual_hashes=perceptual_hashes,
            ocr_text=ocr_text,
            metadata=metadata,
            processing_timestamp=processing_start,
            feature_extraction_metadata=feature_metadata
        )
    
    async def _extract_face_embeddings(
        self, 
        image: np.ndarray, 
        face_detections: Optional[List] = None
    ) -> List[FaceEmbedding]:
        """Extract face embeddings using face_recognition library"""
        face_embeddings = []
        
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            if face_detections is not None:
                # Use provided face detections
                for face_det in face_detections:
                    try:
                        # Extract face region
                        x, y, w, h = face_det.bbox
                        face_crop = rgb_image[y:y+h, x:x+w]
                        
                        # Get face encoding
                        face_locations = [(0, w, h, 0)]  # top, right, bottom, left
                        encodings = face_recognition.face_encodings(face_crop, face_locations)
                        
                        if encodings:
                            face_embeddings.append(FaceEmbedding(
                                embedding=encodings[0],
                                bbox=face_det.bbox,
                                confidence=face_det.confidence,
                                method="face_recognition"
                            ))
                    except Exception as e:
                        logger.error(f"Error processing individual face: {str(e)}")
            else:
                # Detect and encode faces directly
                face_locations = face_recognition.face_locations(rgb_image, model="hog")
                encodings = face_recognition.face_encodings(rgb_image, face_locations)
                
                for i, encoding in enumerate(encodings):
                    if i < len(face_locations):
                        top, right, bottom, left = face_locations[i]
                        bbox = (left, top, right - left, bottom - top)
                        
                        face_embeddings.append(FaceEmbedding(
                            embedding=encoding,
                            bbox=bbox,
                            confidence=1.0,  # face_recognition doesn't provide confidence
                            method="face_recognition"
                        ))
            
        except Exception as e:
            logger.error(f"Error in face embedding extraction: {str(e)}")
        
        return face_embeddings
    
    async def _extract_clip_embedding(self, pil_image: Image.Image) -> Optional[np.ndarray]:
        """Extract CLIP embedding for semantic similarity"""
        try:
            if self.clip_model is None or self.clip_processor is None:
                return None
            
            # Process image
            inputs = self.clip_processor(images=pil_image, return_tensors="pt")
            
            # Get image features
            with torch.no_grad():
                image_features = self.clip_model.get_image_features(**inputs)
                
            # Normalize the features
            image_features = image_features / image_features.norm(p=2, dim=-1, keepdim=True)
            
            return image_features.numpy().flatten()
            
        except Exception as e:
            logger.error(f"Error extracting CLIP embedding: {str(e)}")
            return None
    
    async def _extract_perceptual_hashes(self, pil_image: Image.Image) -> Optional[Dict[str, str]]:
        """Extract multiple types of perceptual hashes"""
        try:
            hashes = {}
            
            # Average hash
            hashes['ahash'] = str(imagehash.average_hash(pil_image))
            
            # Perceptual hash
            hashes['phash'] = str(imagehash.phash(pil_image))
            
            # Difference hash
            hashes['dhash'] = str(imagehash.dhash(pil_image))
            
            # Wavelet hash
            hashes['whash'] = str(imagehash.whash(pil_image))
            
            # Color hash
            hashes['colorhash'] = str(imagehash.colorhash(pil_image))
            
            return hashes
            
        except Exception as e:
            logger.error(f"Error extracting perceptual hashes: {str(e)}")
            return None
    
    async def _extract_ocr_text(self, image: np.ndarray) -> Optional[str]:
        """Extract text from image using OCR"""
        try:
            # Convert to PIL Image
            pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(pil_image, lang='eng')
            
            # Clean up text
            cleaned_text = ' '.join(text.split())
            
            return cleaned_text if cleaned_text.strip() else None
            
        except Exception as e:
            logger.error(f"Error extracting OCR text: {str(e)}")
            return None
    
    async def _extract_metadata(self, image_path: str) -> Optional[Dict[str, Any]]:
        """Extract EXIF and other metadata from image file"""
        try:
            metadata = {}
            
            # Basic file metadata
            file_path = Path(image_path)
            if file_path.exists():
                stat = file_path.stat()
                metadata.update({
                    'file_size': stat.st_size,
                    'created_time': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'file_extension': file_path.suffix.lower()
                })
            
            # EXIF data
            try:
                with open(image_path, 'rb') as f:
                    tags = exifread.process_file(f)
                    
                    exif_data = {}
                    for tag in tags.keys():
                        if tag not in ('JPEGThumbnail', 'TIFFThumbnail', 'Filename', 'EXIF MakerNote'):
                            try:
                                exif_data[tag] = str(tags[tag])
                            except:
                                pass
                    
                    if exif_data:
                        metadata['exif'] = exif_data
                        
                        # Extract important EXIF fields
                        if 'GPS GPSLatitude' in exif_data and 'GPS GPSLongitude' in exif_data:
                            metadata['has_gps'] = True
                        
                        if 'DateTime' in exif_data:
                            metadata['datetime_taken'] = exif_data['DateTime']
                        
                        if 'Image Make' in exif_data:
                            metadata['camera_make'] = exif_data['Image Make']
                        
                        if 'Image Model' in exif_data:
                            metadata['camera_model'] = exif_data['Image Model']
            
            except Exception as e:
                logger.debug(f"Could not extract EXIF data: {str(e)}")
            
            return metadata if metadata else None
            
        except Exception as e:
            logger.error(f"Error extracting metadata: {str(e)}")
            return None
    
    def calculate_hash_distance(self, hash1: str, hash2: str, hash_type: str = 'phash') -> int:
        """Calculate Hamming distance between two perceptual hashes"""
        try:
            if hash_type == 'ahash':
                h1 = imagehash.hex_to_hash(hash1)
                h2 = imagehash.hex_to_hash(hash2)
            elif hash_type == 'phash':
                h1 = imagehash.hex_to_hash(hash1)
                h2 = imagehash.hex_to_hash(hash2)
            elif hash_type == 'dhash':
                h1 = imagehash.hex_to_hash(hash1)
                h2 = imagehash.hex_to_hash(hash2)
            else:
                # For other hash types, use simple string comparison
                return sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
            
            return abs(h1 - h2)
            
        except Exception as e:
            logger.error(f"Error calculating hash distance: {str(e)}")
            return float('inf')
    
    def calculate_embedding_similarity(
        self, 
        embedding1: np.ndarray, 
        embedding2: np.ndarray,
        metric: str = 'cosine'
    ) -> float:
        """Calculate similarity between two embeddings"""
        try:
            if metric == 'cosine':
                # Cosine similarity
                dot_product = np.dot(embedding1, embedding2)
                norm_a = np.linalg.norm(embedding1)
                norm_b = np.linalg.norm(embedding2)
                return dot_product / (norm_a * norm_b)
            
            elif metric == 'euclidean':
                # Euclidean distance (inverted to similarity)
                distance = np.linalg.norm(embedding1 - embedding2)
                return 1.0 / (1.0 + distance)
            
            elif metric == 'manhattan':
                # Manhattan distance (inverted to similarity)
                distance = np.sum(np.abs(embedding1 - embedding2))
                return 1.0 / (1.0 + distance)
            
            else:
                logger.warning(f"Unknown similarity metric: {metric}")
                return 0.0
                
        except Exception as e:
            logger.error(f"Error calculating embedding similarity: {str(e)}")
            return 0.0
    
    async def compare_features(
        self, 
        features1: ImageFeatures, 
        features2: ImageFeatures
    ) -> Dict[str, Any]:
        """Compare two sets of image features"""
        comparison_result = {
            'timestamp': datetime.now().isoformat(),
            'image1': features1.image_path,
            'image2': features2.image_path,
            'face_similarities': [],
            'clip_similarity': None,
            'hash_distances': {},
            'ocr_similarity': None,
            'metadata_matches': {}
        }
        
        # Compare face embeddings
        if features1.face_embeddings and features2.face_embeddings:
            for i, emb1 in enumerate(features1.face_embeddings):
                for j, emb2 in enumerate(features2.face_embeddings):
                    similarity = self.calculate_embedding_similarity(emb1, emb2, 'cosine')
                    comparison_result['face_similarities'].append({
                        'face1_index': i,
                        'face2_index': j,
                        'similarity': float(similarity)
                    })
        
        # Compare CLIP embeddings
        if features1.clip_embedding is not None and features2.clip_embedding is not None:
            clip_sim = self.calculate_embedding_similarity(
                features1.clip_embedding, 
                features2.clip_embedding, 
                'cosine'
            )
            comparison_result['clip_similarity'] = float(clip_sim)
        
        # Compare perceptual hashes
        if features1.perceptual_hashes and features2.perceptual_hashes:
            for hash_type in features1.perceptual_hashes:
                if hash_type in features2.perceptual_hashes:
                    distance = self.calculate_hash_distance(
                        features1.perceptual_hashes[hash_type],
                        features2.perceptual_hashes[hash_type],
                        hash_type
                    )
                    comparison_result['hash_distances'][hash_type] = distance
        
        # Compare OCR text
        if features1.ocr_text and features2.ocr_text:
            # Simple text similarity using sentence transformer
            if self.sentence_transformer:
                try:
                    embeddings = self.sentence_transformer.encode([features1.ocr_text, features2.ocr_text])
                    ocr_similarity = self.calculate_embedding_similarity(embeddings[0], embeddings[1], 'cosine')
                    comparison_result['ocr_similarity'] = float(ocr_similarity)
                except Exception as e:
                    logger.error(f"Error comparing OCR text: {str(e)}")
        
        # Compare metadata
        if features1.metadata and features2.metadata:
            for key in features1.metadata:
                if key in features2.metadata:
                    comparison_result['metadata_matches'][key] = features1.metadata[key] == features2.metadata[key]
        
        return comparison_result


# Singleton instance
feature_extraction_service = FeatureExtractionService()