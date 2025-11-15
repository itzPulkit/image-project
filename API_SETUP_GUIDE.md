# 🔑 API Keys Setup Guide for Image/Video Leak Detection System

This guide will help you set up all the necessary API keys to run the Image/Video Leak Detection System.

## 📋 Required API Keys Summary

| Service | Purpose | Priority | Free Tier Available |
|---------|---------|----------|-------------------|
| **Google Custom Search API** | Web crawling and image searching | HIGH | Yes (100 searches/day) |
| **Google Search Engine ID** | Custom search configuration | HIGH | Yes (with Custom Search API) |
| **Reddit API** | Scan Reddit for leaked content | HIGH | Yes |
| **YouTube Data API** | Scan YouTube for leaked content | MEDIUM | Yes |
| **Hugging Face API** | AI face recognition models | MEDIUM | Yes |
| **Bing Search API** | Alternative search engine | LOW | Yes (3,000 searches/month) |

## 🚀 Quick Setup Steps

### 1. Copy Environment Template
```bash
cd C:\Users\Asus\Documents\image-project\backend
copy .env.example .env
```

### 2. Edit the .env file with your API keys
Open `C:\Users\Asus\Documents\image-project\backend\.env` in a text editor and replace the placeholder values.

---

## 🔧 Detailed Setup Instructions

### 🔍 1. Google Custom Search API (HIGH PRIORITY)
**Purpose**: Essential for web crawling and finding leaked images across the internet.

**Steps**:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the "Custom Search JSON API"
4. Go to "Credentials" → "Create Credentials" → "API Key"
5. Copy the API key

**Next, create Custom Search Engine**:
1. Go to [Google Custom Search](https://cse.google.com/cse/)
2. Click "Add" to create new search engine
3. In "Sites to search", enter `*` (asterisk) to search the entire web
4. Click "Create"
5. Go to "Setup" → "Basics" and copy your "Search engine ID"

**Add to .env file**:
```
GOOGLE_CUSTOM_SEARCH_API_KEY=your_api_key_here
GOOGLE_CUSTOM_SEARCH_ENGINE_ID=your_search_engine_id_here
```

### 📱 2. Reddit API (HIGH PRIORITY)
**Purpose**: Scan Reddit for leaked content and unauthorized image sharing.

**Steps**:
1. Go to [Reddit Apps](https://www.reddit.com/prefs/apps)
2. Click "Create App" or "Create Another App"
3. Fill out the form:
   - **Name**: Image Leak Detector
   - **App type**: Select "script"
   - **Description**: Tool for detecting unauthorized image sharing
   - **About URL**: Leave blank
   - **Redirect URI**: http://localhost:8000
4. Click "Create app"
5. Note down the Client ID (under the app name) and Client Secret

**Add to .env file**:
```
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=ImageLeakDetector/1.0
```

### 📺 3. YouTube Data API (MEDIUM PRIORITY)
**Purpose**: Scan YouTube for leaked video content.

**Steps**:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Use the same project as Google Custom Search
3. Enable "YouTube Data API v3"
4. Use the same API key from step 1, or create a new one
5. Copy the API key

**Add to .env file**:
```
YOUTUBE_API_KEY=your_youtube_api_key_here
```

### 🤖 4. Hugging Face API (MEDIUM PRIORITY)
**Purpose**: Access AI models for face recognition and image analysis.

**Steps**:
1. Go to [Hugging Face](https://huggingface.co/)
2. Create a free account
3. Go to [Settings → Access Tokens](https://huggingface.co/settings/tokens)
4. Click "New token"
5. Enter name: "Image Leak Detection"
6. Select "Read" role
7. Click "Generate a token"
8. Copy the token

**Add to .env file**:
```
HUGGINGFACE_API_TOKEN=your_token_here
```

### 🔍 5. Bing Search API (LOW PRIORITY - Optional)
**Purpose**: Alternative search engine for broader coverage.

**Steps**:
1. Go to [Microsoft Azure Portal](https://portal.azure.com/)
2. Create account if needed (free tier available)
3. Create "Bing Search v7" resource
4. Go to resource → "Keys and Endpoint"
5. Copy one of the keys

**Add to .env file**:
```
BING_SEARCH_API_KEY=your_bing_api_key_here
```

---

## 📝 Configuration File Location

**File Location**: `C:\Users\Asus\Documents\image-project\backend\.env`

**Complete .env template**:
```bash
# Essential APIs (HIGH PRIORITY)
GOOGLE_CUSTOM_SEARCH_API_KEY=your_google_search_api_key_here
GOOGLE_CUSTOM_SEARCH_ENGINE_ID=your_search_engine_id_here
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USER_AGENT=ImageLeakDetector/1.0

# Recommended APIs (MEDIUM PRIORITY)
YOUTUBE_API_KEY=your_youtube_api_key_here
HUGGINGFACE_API_TOKEN=your_huggingface_token_here

# Optional APIs (LOW PRIORITY)
BING_SEARCH_API_KEY=your_bing_api_key_here

# Application Settings
SECRET_KEY=your_super_secret_key_here_change_this
DATABASE_URL=sqlite:///leak_detection.db
LOG_LEVEL=INFO
MAX_UPLOAD_SIZE_MB=50
```

---

## ✅ Verification Steps

After setting up your API keys:

1. **Start the servers**:
   ```bash
   cd C:\Users\Asus\Documents\image-project
   .\start-servers.bat
   ```

2. **Check API status**:
   - Open browser and go to http://localhost:8000/api/v1/system/status
   - You should see the status of all configured APIs

3. **Test the frontend**:
   - Open browser and go to http://localhost:3000
   - Try uploading a test image to verify the connection works

---

## 🆓 Free Tier Limits

| Service | Free Tier Limit |
|---------|----------------|
| Google Custom Search | 100 searches per day |
| Reddit API | 60 requests per minute |
| YouTube Data API | 10,000 quota units per day |
| Hugging Face | 30,000 characters per month |
| Bing Search | 3,000 transactions per month |

---

## 🔧 Troubleshooting

### Common Issues:

1. **"API key not working"**:
   - Check if the API is enabled in Google Cloud Console
   - Verify the key is copied correctly (no extra spaces)
   - Make sure billing is enabled for Google Cloud (even for free tier)

2. **"Reddit authentication failed"**:
   - Verify Client ID and Secret are correct
   - Check that app type is set to "script"

3. **"Search not working"**:
   - Ensure Custom Search Engine is set to search entire web (`*`)
   - Verify both API key and Search Engine ID are set

### Getting Help:
- Check server logs in the backend console window
- Visit http://localhost:8000/docs for API documentation
- Check the browser console for frontend errors

---

## 🎯 Minimum Required Setup

**To get started quickly, you need AT MINIMUM**:
1. ✅ Google Custom Search API + Engine ID
2. ✅ Reddit API credentials
3. ✅ A secure SECRET_KEY

This will enable basic image searching and Reddit scanning functionality.

**Next Steps After Setup**:
1. Run the servers using the batch file
2. Test the system with a sample image
3. Check the API status endpoint
4. Begin scanning for leaked content!

---

## 📞 Support

If you encounter issues:
1. Check the console logs in both server windows
2. Verify all API keys are correctly set in the .env file
3. Ensure all services have active internet connections
4. Test individual APIs using the status endpoint