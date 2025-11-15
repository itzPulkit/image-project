# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

The **Image/Video Leak Detection System** is a comprehensive AI-powered hackathon project designed to detect unauthorized sharing of private images and videos across the web. It implements a sophisticated 10-step pipeline combining computer vision, machine learning, and ethical web scraping to provide privacy protection services.

### Architecture: Full-Stack AI System
- **Frontend**: React + TypeScript with Material-UI, featuring face verification, image upload, and real-time scanning dashboard
- **Backend**: FastAPI + Python with comprehensive ML pipeline including face detection, feature extraction, vector indexing, and leak detection
- **AI/ML Stack**: Multiple models (InsightFace, CLIP, MediaPipe) with FAISS vector search and multi-signal verification

## Development Commands

### Initial Setup
```powershell
# Clone and navigate to project
git clone <repository-url>
cd image-project

# Backend setup
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Frontend setup  
cd ../frontend
npm install

# Install system dependencies
# - Install FFmpeg for video processing
# - Install Redis for task queue (optional for development)
```

### Development Workflow
```powershell
# Terminal 1: Start backend API server
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start frontend development server
cd frontend
npm start

# Access points:
# Frontend: http://localhost:3000  
# API Documentation: http://localhost:8000/docs
# API Health: http://localhost:8000/
```

### Testing Commands
```powershell
# Backend testing
cd backend
pytest --cov=services --cov-report=html

# Frontend testing
cd frontend
npm test
npm test -- --coverage

# Code quality
cd backend
black . --line-length 88
flake8 .

cd frontend
npm run lint
```

## Core Architecture

### 10-Step Leak Detection Pipeline

The system implements a comprehensive pipeline with distinct phases:

#### **Phase 1: Authentication & Ingestion (Steps 0-1)**
- **Step 0**: Face verification with liveness detection using MediaPipe/face-api.js
- **Step 1**: Secure image ingestion with metadata extraction and canonicalization

#### **Phase 2: Feature Processing (Steps 2-4)**
- **Step 2**: Face detection and alignment using multiple models (MTCNN, dlib, MediaPipe)  
- **Step 3**: Multi-modal feature extraction (InsightFace embeddings, CLIP semantic features, perceptual hashing)
- **Step 4**: Vector indexing with FAISS for fast similarity search

#### **Phase 3: Discovery & Detection (Steps 5-8)**
- **Step 5**: Ethical web crawling with robots.txt compliance (Reddit, forums, image boards)
- **Step 6**: Image matching using combined face, semantic, and hash similarities
- **Step 7**: Multi-signal verification combining all evidence types
- **Step 8**: Risk scoring with configurable weights and thresholds

#### **Phase 4: Action & Monitoring (Steps 9-10)**
- **Step 9**: Automated removal report generation with legal templates
- **Step 10**: Continuous monitoring with background task scheduling

### Key Service Components

#### **Backend Services (`backend/services/`)**
- `ingestion.py`: File processing, metadata extraction, and canonicalization
- `face_detection.py`: Face detection and alignment across multiple models
- `feature_extraction.py`: Multi-modal feature extraction (faces, semantics, hashes)
- `vector_indexing.py`: FAISS-based similarity search and indexing
- `crawling.py`: Ethical web scraping with platform-specific crawlers
- `leak_detection.py`: Complete matching and verification pipeline

#### **Frontend Components (`frontend/src/components/`)**
- `HomePage.tsx`: Landing page with pipeline overview and feature showcase
- `FaceVerification.tsx`: Real-time face verification with liveness detection
- `ImageUpload.tsx`: Protected image upload interface
- `ScanResults.tsx`: Real-time scan progress and results display
- `Dashboard.tsx`: Comprehensive monitoring and analytics dashboard
- `Reports.tsx`: Removal report generation and download

## Multi-Signal Risk Scoring

The system combines multiple evidence signals for accurate leak detection:

```python
# Risk scoring formula (configurable weights)
score = 0.5 * face_confidence + 
        0.2 * clip_similarity + 
        0.15 * hash_match_score + 
        0.1 * ocr_similarity + 
        0.05 * metadata_match

# Risk thresholds
CRITICAL = 0.75  # High confidence matches requiring immediate action
HIGH = 0.50      # Likely matches needing verification  
NORMAL = 0.25    # Potential matches for review
INFO = 0.00      # Low confidence matches
```

### Signal Types and Processing
- **Face Embeddings**: 128/512-dimensional vectors using InsightFace
- **Semantic Features**: CLIP vision transformer embeddings  
- **Perceptual Hashing**: dhash, phash for modified image detection
- **OCR Text**: Tesseract-based text extraction and matching
- **Metadata Analysis**: EXIF data comparison and device fingerprinting

## Technology Stack

### Core Dependencies

#### **Backend (Python 3.8+)**
```python
# Web Framework & API
fastapi==0.104.1
uvicorn==0.24.0

# Computer Vision & ML
opencv-python==4.8.1.78  # Image processing
face-recognition==1.3.0   # Face detection
insightface==0.7.3        # Face embeddings
mediapipe==0.10.8         # Face/pose detection
torch==2.1.1              # Deep learning
transformers==4.35.2      # CLIP and other transformers

# Vector Search & Indexing  
faiss-cpu==1.7.4          # Similarity search
annoy==1.17.3             # Alternative vector index

# Web Scraping & Crawling
scrapy==2.11.0            # Web scraping framework
playwright==1.40.0        # Browser automation
selenium==4.15.2          # Web driver

# Task Queue & Async
celery==5.3.4             # Background tasks
redis==5.0.1              # Task queue backend
```

#### **Frontend (Node.js 16+)**
```javascript
// Core Framework
"react": "^18.2.0"
"typescript": "^4.9.5"

// UI Components
"@mui/material": "^5.14.18"        // Material Design
"@mui/icons-material": "^5.14.18"

// Face Detection & WebRTC
"face-api.js": "^0.22.2"           // Client-side face detection
"react-webcam": "^7.1.1"          // Camera access

// Data Visualization
"chart.js": "^4.4.0"               // Charts and graphs
"d3": "^7.8.5"                     // Data visualization
"mermaid": "^10.6.1"               // Flowcharts

// HTTP & Routing
"axios": "^1.6.0"                  // HTTP client
"react-router-dom": "^6.18.0"      // Routing
```

## API Endpoints

### Core Service Endpoints
```javascript
// Authentication
POST /api/v1/face-verification      // Face auth with liveness
POST /api/v1/register              // User registration

// Image Management  
POST /api/v1/upload-protected-images  // Upload images to protect
GET  /api/v1/user/{user_id}/images    // Get user's protected images

// Scanning & Detection
POST /api/v1/scan                     // Start leak detection scan
GET  /api/v1/scan/{scan_id}/results   // Get scan progress/results

// Reporting & Removal
POST /api/v1/generate-removal-report  // Generate removal requests
GET  /api/v1/user/{user_id}/reports   // Get user's reports

// System Monitoring
GET  /api/v1/system/status           // Complete system health
GET  /api/v1/user/{user_id}/monitoring-status  // User monitoring status
```

### Response Examples
```javascript
// Scan results structure
{
  "scan_id": "scan_abc123",
  "status": "completed", 
  "progress": 100.0,
  "matches_found": 3,
  "matches": [
    {
      "source_url": "https://example.com/leaked-image.jpg",
      "platform": "reddit",
      "confidence_score": 0.87,
      "risk_level": "Critical",
      "signals_count": 4,
      "found_at": "2024-01-02T10:30:00Z"
    }
  ]
}
```

## Development Guidelines

### Adding New Platform Crawlers
```python
# Extend the PlatformCrawler base class
class NewPlatformCrawler(PlatformCrawler):
    def __init__(self, config: CrawlConfig):
        super().__init__(config)
        self.platform = "new_platform"
    
    async def crawl_images(self, search_query: str, max_results: int = 50):
        # Implement platform-specific crawling logic
        # Always respect robots.txt and rate limits
        # Use official APIs when available
        pass

# Register in crawling_service.py
crawling_service.register_crawler("new_platform", NewPlatformCrawler)
```

### Extending Feature Extraction
```python
# Add new feature types in feature_extraction.py
async def extract_custom_features(self, image: np.ndarray) -> Dict[str, Any]:
    # Implement custom feature extraction
    return {
        'feature_vector': feature_vector,
        'confidence': confidence_score,
        'metadata': additional_info
    }

# Update FeatureBundle dataclass to include new features
@dataclass
class FeatureBundle:
    # ... existing features
    custom_features: Optional[Dict[str, Any]] = None
```

### Frontend Component Development
```typescript
// Follow the established patterns for new components
import React, { useState, useEffect } from 'react';
import { Box, Typography, Card } from '@mui/material';

interface NewComponentProps {
  userId: string;
  onComplete: (result: any) => void;
}

const NewComponent: React.FC<NewComponentProps> = ({ userId, onComplete }) => {
  const [loading, setLoading] = useState(false);
  
  // Use consistent styling with theme
  return (
    <Card sx={{ maxWidth: 600, margin: '0 auto', p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Component Title
      </Typography>
      {/* Component content */}
    </Card>
  );
};
```

## Performance Considerations

### Vector Search Optimization
- **FAISS Index Types**: Use IVF indices for large datasets (>100K images)
- **Embedding Dimensions**: Balance between accuracy (512-dim) and speed (128-dim)
- **Batch Processing**: Process multiple images simultaneously for efficiency

### Crawling Best Practices
- **Rate Limiting**: Respect platform rate limits (1-2 requests/second default)
- **Session Management**: Reuse HTTP sessions and connection pools
- **Robots.txt Compliance**: Always check and respect robots.txt files
- **Official APIs**: Prefer official APIs over scraping when available

### Resource Management
```python
# Memory management for large image processing
async def process_large_image_batch(images: List[bytes]):
    # Process in chunks to avoid memory issues
    chunk_size = 10
    for i in range(0, len(images), chunk_size):
        chunk = images[i:i + chunk_size]
        await process_image_chunk(chunk)
        # Allow garbage collection between chunks
        import gc; gc.collect()
```

## Security & Privacy

### Data Protection
- **Local Processing**: Face embeddings generated on-device when possible
- **Encrypted Storage**: All user data encrypted at rest using industry standards
- **API Authentication**: JWT-based authentication with refresh tokens
- **Input Validation**: Comprehensive validation for all user inputs

### Ethical Considerations
- **User Consent**: Only process images that users own or have rights to
- **Platform ToS**: Respect Terms of Service for all crawled platforms  
- **GDPR Compliance**: Right to deletion and data portability
- **Rate Limiting**: Respectful crawling that doesn't burden target sites

## Deployment Architecture

### Production Environment Setup
```yaml
# docker-compose.yml structure
services:
  backend:
    build: ./backend
    environment:
      - REDIS_URL=redis://redis:6379
      - DATABASE_URL=postgresql://user:pass@db:5432/leakdetector
    
  frontend:
    build: ./frontend
    
  redis:
    image: redis:alpine
    
  celery-worker:
    build: ./backend
    command: celery -A app.celery worker --loglevel=info
    
  nginx:
    image: nginx:alpine
    # Route /api to backend, / to frontend
```

### Scaling Considerations
- **Horizontal Scaling**: Use Redis for session storage and task distribution
- **Database**: PostgreSQL for production with proper indexing on user_id and image hashes
- **CDN**: Serve static assets through CDN for global performance
- **Load Balancing**: Distribute API requests across multiple backend instances

## Common Development Tasks

### Running the Complete Pipeline
```python
# Test the full pipeline with a sample image
async def test_complete_pipeline():
    # Step 1: Upload protected image
    user_id = "test_user_123"
    image_files = [{'filename': 'test.jpg', 'content': image_bytes, 'content_type': 'image/jpeg'}]
    upload_result = await system.process_user_upload(user_id, image_files)
    
    # Step 2: Start leak detection scan
    scan_result = await system.start_leak_scan(user_id, platforms=['reddit'])
    
    # Step 3: Monitor progress
    progress = await system.get_scan_progress(scan_result['scan_id'])
    print(f"Scan progress: {progress['progress']}%")
```

### Adding New Risk Scoring Rules
```python
# Extend the risk scoring algorithm
def calculate_platform_weight(platform: str) -> float:
    """Platform-specific risk weighting"""
    platform_weights = {
        'reddit': 0.8,      # High visibility
        'private_forums': 1.0,  # Critical if found
        'social_media': 0.9,    # High concern
        'image_boards': 0.7     # Moderate concern
    }
    return platform_weights.get(platform, 0.5)

def calculate_context_risk(context_text: str) -> float:
    """Risk based on surrounding text context"""
    sensitive_keywords = ['revenge', 'leaked', 'private', 'stolen']
    risk_score = 0.0
    for keyword in sensitive_keywords:
        if keyword.lower() in context_text.lower():
            risk_score += 0.2
    return min(risk_score, 1.0)
```

## Important Notes

### Model Files and Setup
- **Face Detection Models**: Download face-api.js models to `frontend/public/models/`
- **InsightFace Models**: Will download automatically on first use
- **CLIP Models**: Cached in `~/.cache/huggingface/` directory

### Environment Variables
```bash
# Required environment variables
DATABASE_URL=postgresql://user:pass@localhost/leakdetector
REDIS_URL=redis://localhost:6379

# Optional API keys for enhanced functionality
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
GOOGLE_CUSTOM_SEARCH_API_KEY=your_google_api_key
```

### System Requirements
- **Python**: 3.8+ (required for some ML libraries)
- **Node.js**: 16+ (for React 18 features)
- **Memory**: 8GB+ recommended (for ML model loading)
- **Storage**: 10GB+ free space (for model files and vector indices)
- **GPU**: Optional but recommended for faster feature extraction

This system represents a comprehensive approach to privacy-preserving leak detection, combining cutting-edge AI with ethical web crawling practices. The modular architecture allows for easy extension and customization while maintaining performance and accuracy.