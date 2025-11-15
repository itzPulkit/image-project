# 🔍 Image/Video Leak Detection System

**Hackathon MVP** - AI-powered system to detect unauthorized sharing of private images and videos across the web.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/react-18.2.0-blue.svg)](https://reactjs.org/)

## ⚡ **READY TO RUN** - Fixed Version

### 🚀 **Start Servers Now:**
```bash
cd C:\Users\Asus\Documents\image-project
.\start-servers.bat
```

### 🔑 **Setup API Keys** (Required for full functionality):
1. **Read setup guide**: `API_SETUP_GUIDE.md`
2. **Edit config file**: `backend\.env`
3. **Minimum needed**: Google Custom Search + Reddit API

### ✅ **Fixed Issues:**
- ✅ Server startup problems resolved
- ✅ Windows compatibility ensured
- ✅ Dependencies installed
- ✅ CORS configuration fixed
- ✅ Error handling improved

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- FFmpeg (for video processing)
- Redis (for task queue)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd image-project
   ```

2. **Set up the backend**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/macOS
   pip install -r requirements.txt
   ```

3. **Set up the frontend**
   ```bash
   cd ../frontend
   npm install
   ```

4. **Start the services**
   ```bash
   # Terminal 1: Backend API
   cd backend
   uvicorn app.main:app --reload

   # Terminal 2: Frontend
   cd frontend
   npm start
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - API Documentation: http://localhost:8000/docs

## 🏗️ Architecture

### 10-Step Leak Detection Pipeline

```mermaid
flowchart TD
    A[Face Auth + Liveness] --> B[Ingest Protected Images]
    B --> C[Face Detection & Alignment]
    C --> D[Feature Extraction]
    D --> E[Vector Indexing]
    E --> F[Web Crawling]
    F --> G[Image Matching]
    G --> H[Multi-Signal Verification]
    H --> I[Risk Scoring]
    I --> J[Reporting & Removal]
    I --> K[Monitoring & Maintenance]
```

### Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Frontend** | React + TypeScript | User interface and face verification |
| **Backend** | FastAPI + Python | REST API and ML processing |
| **Face Detection** | MediaPipe / face-api.js | Liveness detection and face recognition |
| **Feature Extraction** | InsightFace, CLIP, ImageHash | Multiple fingerprinting techniques |
| **Vector Search** | FAISS | Fast similarity search |
| **Database** | SQLite/PostgreSQL | Metadata and user data |
| **Web Scraping** | Scrapy + Playwright | Content discovery |
| **Video Processing** | FFmpeg + PySceneDetect | Keyframe extraction |
| **Task Queue** | Celery + Redis | Background processing |

## 🔧 Features

### ✅ Implemented (MVP)
- **Face Verification**: Liveness detection with blink/head turn challenges
- **API Endpoints**: Complete REST API with FastAPI
- **Frontend UI**: React dashboard with Material-UI components
- **Project Structure**: Organized codebase ready for development

### 🚧 In Development
- Face detection and alignment (Step 2)
- Feature extraction pipeline (Step 3)  
- Vector indexing system (Step 4)
- Web scraping system (Step 5)
- Matching algorithms (Step 6)
- Multi-signal verification (Step 7)
- Risk scoring (Step 8)
- Reporting system (Step 9)
- Monitoring system (Step 10)

## 🎯 Risk Scoring System

The system combines multiple signals to provide accurate leak detection:

```python
score = 0.5 * face_confidence + 
        0.2 * log(1+num_matches)/log(1+N) + 
        0.15 * platform_weight + 
        0.15 * sensitive_flags
```

**Risk Categories:**
- 🔴 **Critical** (≥0.75): High confidence matches requiring immediate action
- 🟠 **High** (0.5-0.75): Likely matches needing verification  
- 🟡 **Normal** (0.25-0.5): Potential matches for review
- 🔵 **Info** (<0.25): Low confidence matches

## 🌐 API Endpoints

### Core Endpoints
- `POST /api/v1/face-verification` - Face authentication with liveness
- `POST /api/v1/upload-protected-images` - Upload images to protect
- `POST /api/v1/scan` - Start leak detection scan
- `GET /api/v1/scan/{scan_id}/results` - Get scan results
- `POST /api/v1/generate-removal-report` - Generate removal requests

### Example Usage
```javascript
// Start face verification
const response = await fetch('/api/v1/face-verification', {
  method: 'POST',
  body: formData // Contains user_id and image
});

// Upload protected images
const uploadResponse = await fetch('/api/v1/upload-protected-images', {
  method: 'POST', 
  body: formData // Contains user_id and files
});
```

## 🔒 Privacy & Security

- **Local Processing**: Face embeddings generated on-device when possible
- **Encrypted Storage**: User data encrypted at rest
- **API Authentication**: JWT-based authentication system
- **GDPR Compliant**: Right to deletion and data portability

## 📊 Performance Metrics

| Metric | Target | Current |
|--------|---------|---------|
| Face Detection Accuracy | >95% | TBD |
| False Positive Rate | <5% | TBD |
| Processing Speed | <2s per image | TBD |
| Crawling Rate | 1000 images/min | TBD |

## 🤝 Contributing

This is a hackathon project, but contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 Legal Considerations

⚠️ **Important**: This system is designed to help users detect unauthorized sharing of their private content. Users must:

- Only search for content they own or have rights to
- Respect platform Terms of Service when crawling
- Follow local laws regarding privacy and data protection
- Use official APIs when available instead of scraping

## 🗓️ Roadmap

### Phase 1: Core MVP (Current)
- [x] Project setup and architecture
- [x] Face verification system
- [x] Basic API endpoints
- [ ] Feature extraction pipeline

### Phase 2: Detection Engine
- [ ] Multi-platform crawling system
- [ ] Advanced matching algorithms
- [ ] Risk scoring implementation

### Phase 3: Production Ready  
- [ ] Scalable deployment
- [ ] Advanced reporting
- [ ] Real-time monitoring

## 📞 Support

For hackathon judges and team members:
- **Demo**: Available at presentation
- **Documentation**: See `/docs` folder
- **Issues**: Create GitHub issues for bugs

## 📜 License

MIT License - see LICENSE file for details.

---

**Built for [Hackathon Name] 2024** 🏆
*Protecting privacy through AI-powered leak detection*