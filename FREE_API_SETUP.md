# 🔓 FREE API Keys Setup Guide

This guide helps you set up **completely FREE** API keys for the Image/Video Leak Detection System. No paid services or credit cards required!

## 🎯 Quick Start

1. **Run the setup script** (interactive guide):
   ```bash
   cd backend
   python setup_free_apis.py
   ```

2. **Validate your API keys**:
   ```bash
   python validate_apis.py
   ```

3. **Start the application**:
   ```bash
   python -m app.main
   ```

## 📋 Required FREE API Keys

### Essential APIs (Pick at least 3)
- ✅ **Google Custom Search** - Web image search (100 searches/day)
- ✅ **Bing Search** - Alternative image search (1,000 searches/month) 
- ✅ **Reddit API** - Social media content (100 requests/minute)
- ✅ **Hugging Face** - AI/ML models (rate limited but free)

### Optional APIs  
- ⭐ **YouTube Data API** - Video search (10,000 units/day)
- ⭐ **Twitter API v2** - Tweet monitoring (500,000 tweets/month)

## 🔧 Manual Setup Instructions

### 1. Google Custom Search API (FREE)

**Benefits**: Search images across the entire web  
**Free Tier**: 100 searches/day

**Steps**:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project or select existing
3. Enable [Custom Search JSON API](https://console.cloud.google.com/apis/library/customsearch.googleapis.com)
4. Go to [API Credentials](https://console.cloud.google.com/apis/credentials)
   - Click "Create Credentials" → "API Key"
   - Copy the API key
5. Go to [Custom Search Engine](https://cse.google.com/cse/create/new)
   - Enter any website (e.g., `example.com`)
   - Click "Create"
   - Go to "Setup" → Enable "Image search" and "Search the entire web"
   - Copy the Search Engine ID

**Environment Variables**:
```bash
GOOGLE_CUSTOM_SEARCH_API_KEY=your_api_key_here
GOOGLE_CUSTOM_SEARCH_ENGINE_ID=your_search_engine_id_here
```

### 2. Bing Search API (FREE)

**Benefits**: Alternative image search engine  
**Free Tier**: 1,000 transactions/month

**Steps**:
1. Go to [Azure Portal](https://portal.azure.com/)
2. Create Bing Search v7 resource:
   - Search for "Bing Search"
   - Select "Bing Search v7"
   - Choose **"Free F1"** pricing tier
3. Go to resource → "Keys and Endpoint" → Copy Key 1

**Environment Variables**:
```bash
BING_SEARCH_API_KEY=your_bing_api_key_here
```

### 3. Reddit API (FREE)

**Benefits**: Search Reddit for images and discussions  
**Free Tier**: 100 requests/minute

**Steps**:
1. Go to [Reddit App Preferences](https://www.reddit.com/prefs/apps)
2. Click "Create App":
   - Choose "script" type
   - Set redirect URI: `http://localhost:8080`
3. Note down:
   - Client ID: string under the app name
   - Client Secret: "secret" field

**Environment Variables**:
```bash
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
```

### 4. Hugging Face API (FREE)

**Benefits**: AI models for face detection, embeddings, etc.  
**Free Tier**: Rate limited but no usage charges

**Steps**:
1. Create account at [Hugging Face](https://huggingface.co/join)
2. Go to [Access Tokens](https://huggingface.co/settings/tokens)
3. Click "New token" → Choose "Read" permissions
4. Copy the token

**Environment Variables**:
```bash
HUGGINGFACE_API_TOKEN=your_hf_token_here
```

### 5. YouTube Data API (FREE) - Optional

**Benefits**: Search YouTube videos  
**Free Tier**: 10,000 quota units/day

**Steps**:
1. Use same Google Cloud project as Custom Search
2. Enable [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com)
3. Use the same API key from Google Custom Search

**Environment Variables**:
```bash
YOUTUBE_API_KEY=your_google_api_key  # Same as Google Custom Search
```

### 6. Twitter API v2 (FREE) - Optional

**Benefits**: Search tweets for leaked content  
**Free Tier**: 500,000 tweets/month

**⚠️ Note**: Approval can take 1-7 days

**Steps**:
1. Apply for [Twitter Developer Account](https://developer.twitter.com/en/apply-for-access)
2. Create new app (not project) in Developer Portal
3. Go to app → "Keys and tokens" → Generate Bearer Token

**Environment Variables**:
```bash
TWITTER_BEARER_TOKEN=your_twitter_bearer_token
```

## 📁 Configuration File

Your API keys will be saved in `backend/.env`:

```bash
# Search Engines
GOOGLE_CUSTOM_SEARCH_API_KEY=your_google_api_key
GOOGLE_CUSTOM_SEARCH_ENGINE_ID=your_search_engine_id
BING_SEARCH_API_KEY=your_bing_api_key

# Social Media
REDDIT_CLIENT_ID=your_reddit_client_id  
REDDIT_CLIENT_SECRET=your_reddit_client_secret
YOUTUBE_API_KEY=your_youtube_api_key
TWITTER_BEARER_TOKEN=your_twitter_token

# AI/ML
HUGGINGFACE_API_TOKEN=your_huggingface_token

# App Settings (defaults)
ENVIRONMENT=development
DATABASE_URL=sqlite:///./leak_detection.db
SECRET_KEY=your-secret-key
MAX_FILE_SIZE=100MB
RATE_LIMIT_PER_MINUTE=60
LOG_LEVEL=INFO
```

## 🧪 Testing Your Setup

Run the validation script to test all your API keys:

```bash
cd backend
python validate_apis.py
```

**Expected Output**:
```
🔍 Starting API Validation...
============================================================
📊 API Validation Results:
============================================================
✅ Google Custom Search: Working
✅ Bing Search: Working  
✅ Reddit API: Working
🔄 Hugging Face API: Model loading (API key valid)
❌ YouTube API: Not configured
❌ Twitter API: Not configured
============================================================
📈 Summary: 4/6 APIs working
🎉 System has enough APIs to function!
```

## 💡 Tips for Success

### Free Tier Limits
- **Google**: 100 searches/day (resets daily)
- **Bing**: 1,000 searches/month (resets monthly) 
- **Reddit**: 100 requests/minute
- **Hugging Face**: Rate limited (varies by model)
- **YouTube**: 10,000 units/day
- **Twitter**: 500,000 tweets/month

### Optimization Strategies
- **Cache results** to avoid repeat API calls
- **Rotate between APIs** (Google → Bing) for more coverage
- **Use Reddit for social media** before Twitter (faster approval)
- **Start with Hugging Face** for AI features (no approval needed)

### Common Issues
1. **Google Custom Search returns no results**: 
   - Enable "Search the entire web" in Custom Search Engine settings
   - Enable "Image search" in the Control Panel

2. **Reddit API authentication fails**:
   - Double-check client ID and secret
   - Ensure app type is set to "script"

3. **Hugging Face models loading**:
   - Some models need warm-up time
   - Status "loading" means API key is valid

4. **Twitter API not approved**:
   - System works without Twitter
   - Apply early as approval takes time

## 🎯 Minimum Requirements

**To run the system, you need at least:**
- ✅ 1 Search API (Google **OR** Bing)
- ✅ 1 Social API (Reddit recommended)  
- ✅ 1 AI API (Hugging Face)

**= 3 total APIs minimum**

## 🚀 After Setup

Once your APIs are configured:

1. **Start the backend**:
   ```bash
   cd backend
   python -m app.main
   ```

2. **Visit the API docs**: http://localhost:8000/docs

3. **Test with sample upload** via the web interface

4. **Monitor logs** for API usage and rate limits

## 📞 Support

If you encounter issues:
1. Run `python validate_apis.py` to identify problems
2. Check the logs in the console output
3. Verify your `.env` file has the correct format
4. Ensure all APIs are enabled in their respective consoles

---

🎉 **Congratulations!** You now have a fully functional leak detection system using only **FREE** APIs!