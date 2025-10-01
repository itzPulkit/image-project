"""
Step 4: Vector Indexing System
Fast similarity search using FAISS with SQLite/PostgreSQL metadata storage
"""

import logging
import sqlite3
import json
import pickle
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import asyncio

import numpy as np
import faiss
from sqlalchemy import create_engine, Column, String, DateTime, Integer, Text, Float, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.sqlite import BLOB

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()


class ImageFeatureRecord(Base):
    """SQLAlchemy model for image feature metadata"""
    __tablename__ = 'image_features'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, nullable=False, index=True)
    image_path = Column(String, nullable=False)
    image_hash = Column(String, nullable=False, index=True)
    
    # Feature metadata
    face_embeddings_count = Column(Integer, default=0)
    has_clip_embedding = Column(Integer, default=0)  # SQLite boolean
    perceptual_hashes = Column(Text)  # JSON string
    ocr_text = Column(Text)
    metadata = Column(Text)  # JSON string
    
    # Processing metadata
    processing_timestamp = Column(DateTime, default=datetime.utcnow)
    feature_extraction_metadata = Column(Text)  # JSON string
    
    # Index references
    face_index_ids = Column(Text)  # JSON array of FAISS index IDs
    clip_index_id = Column(Integer)  # FAISS index ID for CLIP embedding


@dataclass
class SearchResult:
    """Search result with similarity score and metadata"""
    image_id: int
    user_id: str
    image_path: str
    similarity_score: float
    distance: float
    metadata: Dict[str, Any]
    match_type: str  # 'face', 'clip', 'hash'


@dataclass
class IndexStats:
    """Statistics about the vector indices"""
    total_images: int
    total_face_embeddings: int
    total_clip_embeddings: int
    index_size_bytes: int
    last_updated: datetime


class VectorIndexService:
    """Service for fast similarity search using FAISS indices"""
    
    def __init__(self, db_path: str = "assets/vector_index.db", index_path: str = "assets/indices"):
        self.db_path = db_path
        self.index_path = Path(index_path)
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        # FAISS indices
        self.face_index = None
        self.clip_index = None
        
        # Database
        self.engine = None
        self.SessionLocal = None
        
        # Index dimensions
        self.face_embedding_dim = 128  # face_recognition default
        self.clip_embedding_dim = 512  # CLIP ViT-B/32
        
        self._initialize_database()
        self._load_indices()
    
    def _initialize_database(self):
        """Initialize SQLite database"""
        try:
            # Ensure directory exists
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
            
            self.engine = create_engine(f'sqlite:///{self.db_path}', echo=False)
            Base.metadata.create_all(bind=self.engine)
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            
            logger.info(f"Database initialized at {self.db_path}")
            
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
    
    def _load_indices(self):
        """Load existing FAISS indices from disk"""
        try:
            face_index_path = self.index_path / "face_embeddings.index"
            clip_index_path = self.index_path / "clip_embeddings.index"
            
            if face_index_path.exists():
                self.face_index = faiss.read_index(str(face_index_path))
                logger.info(f"Loaded face index with {self.face_index.ntotal} vectors")
            else:
                # Create new index
                self.face_index = faiss.IndexFlatIP(self.face_embedding_dim)  # Inner product (cosine similarity)
                logger.info("Created new face embedding index")
            
            if clip_index_path.exists():
                self.clip_index = faiss.read_index(str(clip_index_path))
                logger.info(f"Loaded CLIP index with {self.clip_index.ntotal} vectors")
            else:
                # Create new index
                self.clip_index = faiss.IndexFlatIP(self.clip_embedding_dim)
                logger.info("Created new CLIP embedding index")
                
        except Exception as e:
            logger.error(f"Error loading indices: {str(e)}")
            # Fallback to new indices
            self.face_index = faiss.IndexFlatIP(self.face_embedding_dim)
            self.clip_index = faiss.IndexFlatIP(self.clip_embedding_dim)
    
    def _save_indices(self):
        """Save FAISS indices to disk"""
        try:
            if self.face_index is not None:
                face_index_path = self.index_path / "face_embeddings.index"
                faiss.write_index(self.face_index, str(face_index_path))
                logger.info(f"Saved face index with {self.face_index.ntotal} vectors")
            
            if self.clip_index is not None:
                clip_index_path = self.index_path / "clip_embeddings.index"
                faiss.write_index(self.clip_index, str(clip_index_path))
                logger.info(f"Saved CLIP index with {self.clip_index.ntotal} vectors")
                
        except Exception as e:
            logger.error(f"Error saving indices: {str(e)}")
    
    async def add_image_features(
        self, 
        user_id: str, 
        image_path: str, 
        features,  # ImageFeatures object from feature extraction
        image_hash: str
    ) -> int:
        """Add image features to the vector index and database"""
        
        try:
            session = self.SessionLocal()
            
            # Create database record
            record = ImageFeatureRecord(
                user_id=user_id,
                image_path=image_path,
                image_hash=image_hash,
                face_embeddings_count=len(features.face_embeddings) if features.face_embeddings else 0,
                has_clip_embedding=1 if features.clip_embedding is not None else 0,
                perceptual_hashes=json.dumps(features.perceptual_hashes) if features.perceptual_hashes else None,
                ocr_text=features.ocr_text,
                metadata=json.dumps(features.metadata) if features.metadata else None,
                processing_timestamp=features.processing_timestamp or datetime.utcnow(),
                feature_extraction_metadata=json.dumps(features.feature_extraction_metadata) if features.feature_extraction_metadata else None
            )
            
            session.add(record)
            session.commit()
            image_record_id = record.id
            
            # Add face embeddings to FAISS index
            face_index_ids = []
            if features.face_embeddings and len(features.face_embeddings) > 0:
                # Normalize embeddings for cosine similarity
                face_vectors = np.array(features.face_embeddings, dtype=np.float32)
                face_vectors = face_vectors / np.linalg.norm(face_vectors, axis=1, keepdims=True)
                
                # Add to FAISS index
                start_id = self.face_index.ntotal
                self.face_index.add(face_vectors)
                face_index_ids = list(range(start_id, start_id + len(face_vectors)))
                
                logger.info(f"Added {len(face_vectors)} face embeddings to index")
            
            # Add CLIP embedding to FAISS index
            clip_index_id = None
            if features.clip_embedding is not None:
                # Normalize embedding
                clip_vector = features.clip_embedding.astype(np.float32).reshape(1, -1)
                clip_vector = clip_vector / np.linalg.norm(clip_vector, axis=1, keepdims=True)
                
                # Add to FAISS index
                clip_index_id = self.clip_index.ntotal
                self.clip_index.add(clip_vector)
                
                logger.info("Added CLIP embedding to index")
            
            # Update database record with index IDs
            record.face_index_ids = json.dumps(face_index_ids)
            record.clip_index_id = clip_index_id
            session.commit()
            session.close()
            
            # Save indices periodically
            if (self.face_index.ntotal + self.clip_index.ntotal) % 100 == 0:
                self._save_indices()
            
            return image_record_id
            
        except Exception as e:
            logger.error(f"Error adding image features: {str(e)}")
            if session:
                session.rollback()
                session.close()
            raise
    
    async def search_similar_faces(
        self, 
        query_embedding: np.ndarray, 
        top_k: int = 10,
        similarity_threshold: float = 0.6,
        user_filter: Optional[str] = None
    ) -> List[SearchResult]:
        """Search for similar faces using face embeddings"""
        
        try:
            if self.face_index is None or self.face_index.ntotal == 0:
                return []
            
            # Normalize query embedding
            query_vector = query_embedding.astype(np.float32).reshape(1, -1)
            query_vector = query_vector / np.linalg.norm(query_vector, axis=1, keepdims=True)
            
            # Search FAISS index
            similarities, indices = self.face_index.search(query_vector, min(top_k * 2, self.face_index.ntotal))
            
            results = []
            session = self.SessionLocal()
            
            for i, (similarity, face_index_id) in enumerate(zip(similarities[0], indices[0])):
                if similarity < similarity_threshold:
                    continue
                
                # Find the image record that contains this face embedding
                records = session.query(ImageFeatureRecord).all()
                matching_record = None
                
                for record in records:
                    if record.face_index_ids:
                        face_ids = json.loads(record.face_index_ids)
                        if int(face_index_id) in face_ids:
                            matching_record = record
                            break
                
                if matching_record and (not user_filter or matching_record.user_id != user_filter):
                    metadata = json.loads(matching_record.metadata) if matching_record.metadata else {}
                    
                    results.append(SearchResult(
                        image_id=matching_record.id,
                        user_id=matching_record.user_id,
                        image_path=matching_record.image_path,
                        similarity_score=float(similarity),
                        distance=1.0 - float(similarity),  # Convert similarity to distance
                        metadata=metadata,
                        match_type="face"
                    ))
            
            session.close()
            return sorted(results, key=lambda x: x.similarity_score, reverse=True)[:top_k]
            
        except Exception as e:
            logger.error(f"Error searching similar faces: {str(e)}")
            return []
    
    async def search_similar_images(
        self, 
        query_embedding: np.ndarray, 
        top_k: int = 10,
        similarity_threshold: float = 0.7,
        user_filter: Optional[str] = None
    ) -> List[SearchResult]:
        """Search for similar images using CLIP embeddings"""
        
        try:
            if self.clip_index is None or self.clip_index.ntotal == 0:
                return []
            
            # Normalize query embedding
            query_vector = query_embedding.astype(np.float32).reshape(1, -1)
            query_vector = query_vector / np.linalg.norm(query_vector, axis=1, keepdims=True)
            
            # Search FAISS index
            similarities, indices = self.clip_index.search(query_vector, min(top_k * 2, self.clip_index.ntotal))
            
            results = []
            session = self.SessionLocal()
            
            for similarity, clip_index_id in zip(similarities[0], indices[0]):
                if similarity < similarity_threshold:
                    continue
                
                # Find the image record with this CLIP embedding
                record = session.query(ImageFeatureRecord).filter(
                    ImageFeatureRecord.clip_index_id == int(clip_index_id)
                ).first()
                
                if record and (not user_filter or record.user_id != user_filter):
                    metadata = json.loads(record.metadata) if record.metadata else {}
                    
                    results.append(SearchResult(
                        image_id=record.id,
                        user_id=record.user_id,
                        image_path=record.image_path,
                        similarity_score=float(similarity),
                        distance=1.0 - float(similarity),
                        metadata=metadata,
                        match_type="clip"
                    ))
            
            session.close()
            return sorted(results, key=lambda x: x.similarity_score, reverse=True)[:top_k]
            
        except Exception as e:
            logger.error(f"Error searching similar images: {str(e)}")
            return []
    
    async def search_by_perceptual_hash(
        self, 
        query_hashes: Dict[str, str], 
        max_distance: int = 8,
        user_filter: Optional[str] = None
    ) -> List[SearchResult]:
        """Search for similar images using perceptual hashes"""
        
        try:
            results = []
            session = self.SessionLocal()
            
            # Get all records with perceptual hashes
            records = session.query(ImageFeatureRecord).filter(
                ImageFeatureRecord.perceptual_hashes.isnot(None)
            )
            
            if user_filter:
                records = records.filter(ImageFeatureRecord.user_id != user_filter)
            
            for record in records:
                try:
                    stored_hashes = json.loads(record.perceptual_hashes)
                    best_distance = float('inf')
                    best_hash_type = None
                    
                    # Compare each hash type
                    for hash_type, query_hash in query_hashes.items():
                        if hash_type in stored_hashes:
                            distance = self._calculate_hamming_distance(query_hash, stored_hashes[hash_type])
                            if distance < best_distance:
                                best_distance = distance
                                best_hash_type = hash_type
                    
                    if best_distance <= max_distance:
                        # Convert distance to similarity score (0-1)
                        similarity_score = max(0.0, 1.0 - (best_distance / 64.0))  # Assuming 64-bit hash
                        
                        metadata = json.loads(record.metadata) if record.metadata else {}
                        metadata['best_hash_type'] = best_hash_type
                        metadata['hash_distance'] = int(best_distance)
                        
                        results.append(SearchResult(
                            image_id=record.id,
                            user_id=record.user_id,
                            image_path=record.image_path,
                            similarity_score=similarity_score,
                            distance=best_distance,
                            metadata=metadata,
                            match_type="hash"
                        ))
                        
                except Exception as e:
                    logger.error(f"Error processing hash record {record.id}: {str(e)}")
            
            session.close()
            return sorted(results, key=lambda x: x.similarity_score, reverse=True)
            
        except Exception as e:
            logger.error(f"Error searching by perceptual hash: {str(e)}")
            return []
    
    def _calculate_hamming_distance(self, hash1: str, hash2: str) -> int:
        """Calculate Hamming distance between two hex hash strings"""
        if len(hash1) != len(hash2):
            return float('inf')
        
        return sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
    
    async def get_user_images(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all indexed images for a user"""
        try:
            session = self.SessionLocal()
            records = session.query(ImageFeatureRecord).filter(
                ImageFeatureRecord.user_id == user_id
            ).all()
            
            results = []
            for record in records:
                results.append({
                    'id': record.id,
                    'image_path': record.image_path,
                    'image_hash': record.image_hash,
                    'face_embeddings_count': record.face_embeddings_count,
                    'has_clip_embedding': bool(record.has_clip_embedding),
                    'ocr_text': record.ocr_text,
                    'processing_timestamp': record.processing_timestamp.isoformat() if record.processing_timestamp else None
                })
            
            session.close()
            return results
            
        except Exception as e:
            logger.error(f"Error getting user images: {str(e)}")
            return []
    
    async def get_index_stats(self) -> IndexStats:
        """Get statistics about the vector indices"""
        try:
            session = self.SessionLocal()
            
            total_images = session.query(ImageFeatureRecord).count()
            total_face_embeddings = self.face_index.ntotal if self.face_index else 0
            total_clip_embeddings = self.clip_index.ntotal if self.clip_index else 0
            
            # Estimate index size
            face_size = total_face_embeddings * self.face_embedding_dim * 4  # float32
            clip_size = total_clip_embeddings * self.clip_embedding_dim * 4
            total_size = face_size + clip_size
            
            session.close()
            
            return IndexStats(
                total_images=total_images,
                total_face_embeddings=total_face_embeddings,
                total_clip_embeddings=total_clip_embeddings,
                index_size_bytes=total_size,
                last_updated=datetime.utcnow()
            )
            
        except Exception as e:
            logger.error(f"Error getting index stats: {str(e)}")
            return IndexStats(0, 0, 0, 0, datetime.utcnow())
    
    async def remove_user_data(self, user_id: str) -> int:
        """Remove all data for a user (GDPR compliance)"""
        try:
            session = self.SessionLocal()
            
            # Get records to remove
            records = session.query(ImageFeatureRecord).filter(
                ImageFeatureRecord.user_id == user_id
            ).all()
            
            removed_count = len(records)
            
            # Note: In a production system, you'd need to rebuild FAISS indices
            # to actually remove the vectors. For now, we just mark as deleted in DB.
            for record in records:
                session.delete(record)
            
            session.commit()
            session.close()
            
            logger.info(f"Removed {removed_count} records for user {user_id}")
            return removed_count
            
        except Exception as e:
            logger.error(f"Error removing user data: {str(e)}")
            return 0
    
    def __del__(self):
        """Cleanup: save indices when service is destroyed"""
        try:
            self._save_indices()
        except:
            pass


# Singleton instance
vector_index_service = VectorIndexService()