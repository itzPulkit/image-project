#!/usr/bin/env python3
"""
Free API Keys Setup Guide
Interactive script to help users obtain and configure FREE API keys for the leak detection system
"""

import os
import sys
import webbrowser
from pathlib import Path
from typing import Dict, List, Optional

def print_header(title: str):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_step(step: str, description: str):
    """Print a formatted step"""
    print(f"\n📌 {step}")
    print(f"   {description}")

def open_url(url: str, description: str):
    """Open URL in browser with user confirmation"""
    response = input(f"\n🔗 Open {description}? (y/n): ").lower()
    if response == 'y':
        webbrowser.open(url)
        print(f"   Opened: {url}")
    else:
        print(f"   Manual URL: {url}")

class APISetupGuide:
    """Guide for setting up free API keys"""
    
    def __init__(self):
        self.env_file = Path("backend/.env")
        self.api_keys = {}
    
    def google_custom_search_setup(self):
        """Guide for Google Custom Search API"""
        print_header("🔍 Google Custom Search API (FREE)")
        
        print("Benefits: Search images across the entire web")
        print("Free Tier: 100 searches/day")
        
        print_step("Step 1", "Go to Google Cloud Console")
        open_url("https://console.cloud.google.com/", "Google Cloud Console")
        
        print_step("Step 2", "Create a new project or select existing one")
        
        print_step("Step 3", "Enable Custom Search JSON API")
        open_url("https://console.cloud.google.com/apis/library/customsearch.googleapis.com", "Custom Search API")
        
        print_step("Step 4", "Create API credentials")
        open_url("https://console.cloud.google.com/apis/credentials", "API Credentials")
        print("   - Click 'Create Credentials' → 'API Key'")
        print("   - Copy the API key")
        
        print_step("Step 5", "Create Custom Search Engine")
        open_url("https://cse.google.com/cse/create/new", "Custom Search Engine")
        print("   - Enter any website (e.g., example.com)")
        print("   - Click 'Create'")
        print("   - Go to 'Setup' → Enable 'Image search'")
        print("   - Copy the Search Engine ID")
        
        api_key = input("\n🔑 Enter your Google API Key: ").strip()
        search_id = input("🆔 Enter your Search Engine ID: ").strip()
        
        if api_key and search_id:
            self.api_keys['GOOGLE_CUSTOM_SEARCH_API_KEY'] = api_key
            self.api_keys['GOOGLE_CUSTOM_SEARCH_ENGINE_ID'] = search_id
            print("✅ Google Custom Search configured!")
        
    def bing_search_setup(self):
        """Guide for Bing Search API"""
        print_header("🔍 Bing Search API (FREE)")
        
        print("Benefits: Alternative image search engine")
        print("Free Tier: 1,000 transactions/month")
        
        print_step("Step 1", "Go to Azure Portal")
        open_url("https://portal.azure.com/", "Azure Portal")
        
        print_step("Step 2", "Create Bing Search v7 resource")
        print("   - Search for 'Bing Search'")
        print("   - Select 'Bing Search v7'")
        print("   - Choose 'Free F1' pricing tier")
        
        print_step("Step 3", "Get API key")
        print("   - Go to your resource → 'Keys and Endpoint'")
        print("   - Copy Key 1")
        
        api_key = input("\n🔑 Enter your Bing API Key: ").strip()
        
        if api_key:
            self.api_keys['BING_SEARCH_API_KEY'] = api_key
            print("✅ Bing Search configured!")
    
    def reddit_api_setup(self):
        """Guide for Reddit API"""
        print_header("🔍 Reddit API (FREE)")
        
        print("Benefits: Search Reddit for images and discussions")
        print("Free Tier: 100 requests/minute")
        
        print_step("Step 1", "Go to Reddit Apps")
        open_url("https://www.reddit.com/prefs/apps", "Reddit App Preferences")
        
        print_step("Step 2", "Create new app")
        print("   - Click 'Create App'")
        print("   - Choose 'script' type")
        print("   - Set redirect uri: http://localhost:8080")
        
        print_step("Step 3", "Get credentials")
        print("   - Client ID: string under app name")
        print("   - Client Secret: 'secret' field")
        
        client_id = input("\n🆔 Enter Reddit Client ID: ").strip()
        client_secret = input("🔐 Enter Reddit Client Secret: ").strip()
        
        if client_id and client_secret:
            self.api_keys['REDDIT_CLIENT_ID'] = client_id
            self.api_keys['REDDIT_CLIENT_SECRET'] = client_secret
            print("✅ Reddit API configured!")
    
    def youtube_api_setup(self):
        """Guide for YouTube Data API"""
        print_header("🎬 YouTube Data API (FREE)")
        
        print("Benefits: Search YouTube videos")
        print("Free Tier: 10,000 quota units/day")
        
        print_step("Step 1", "Go to Google Cloud Console (same project as Custom Search)")
        open_url("https://console.cloud.google.com/apis/library/youtube.googleapis.com", "YouTube Data API")
        
        print_step("Step 2", "Enable YouTube Data API v3")
        
        print_step("Step 3", "Use same API key from Google Custom Search")
        print("   (You can reuse the Google API key)")
        
        use_existing = input("\n🔄 Use existing Google API key? (y/n): ").lower()
        if use_existing == 'y' and 'GOOGLE_CUSTOM_SEARCH_API_KEY' in self.api_keys:
            self.api_keys['YOUTUBE_API_KEY'] = self.api_keys['GOOGLE_CUSTOM_SEARCH_API_KEY']
            print("✅ YouTube API configured!")
        else:
            api_key = input("🔑 Enter YouTube API Key: ").strip()
            if api_key:
                self.api_keys['YOUTUBE_API_KEY'] = api_key
                print("✅ YouTube API configured!")
    
    def huggingface_setup(self):
        """Guide for Hugging Face API"""
        print_header("🤖 Hugging Face API (FREE)")
        
        print("Benefits: AI models for face detection, embeddings, etc.")
        print("Free Tier: Rate limited but no usage charges")
        
        print_step("Step 1", "Create Hugging Face account")
        open_url("https://huggingface.co/join", "Hugging Face Signup")
        
        print_step("Step 2", "Create access token")
        open_url("https://huggingface.co/settings/tokens", "Access Tokens")
        print("   - Click 'New token'")
        print("   - Choose 'Read' permissions")
        
        api_token = input("\n🔑 Enter Hugging Face API Token: ").strip()
        
        if api_token:
            self.api_keys['HUGGINGFACE_API_TOKEN'] = api_token
            print("✅ Hugging Face configured!")
    
    def twitter_api_setup(self):
        """Guide for Twitter API"""
        print_header("🐦 Twitter API v2 (FREE)")
        
        print("Benefits: Search tweets for leaked content")
        print("Free Tier: 500,000 tweets/month")
        
        print_step("Step 1", "Apply for Twitter Developer Account")
        open_url("https://developer.twitter.com/en/apply-for-access", "Twitter Developer Portal")
        
        print_step("Step 2", "Create new app")
        print("   - Go to Developer Portal")
        print("   - Create 'App' (not Project)")
        
        print_step("Step 3", "Get Bearer Token")
        print("   - Go to your app → 'Keys and tokens'")
        print("   - Generate Bearer Token")
        
        print("\n⚠️  Note: Twitter API approval can take 1-7 days")
        
        bearer_token = input("\n🔑 Enter Twitter Bearer Token (or press Enter to skip): ").strip()
        
        if bearer_token:
            self.api_keys['TWITTER_BEARER_TOKEN'] = bearer_token
            print("✅ Twitter API configured!")
        else:
            print("⏭️  Skipping Twitter API for now")
    
    def save_env_file(self):
        """Save API keys to .env file"""
        if not self.api_keys:
            print("\n❌ No API keys configured!")
            return
        
        print_header("💾 Saving Configuration")
        
        # Read existing .env file if it exists
        existing_keys = {}
        if self.env_file.exists():
            with open(self.env_file, 'r') as f:
                for line in f:
                    if '=' in line and not line.strip().startswith('#'):
                        key, value = line.strip().split('=', 1)
                        existing_keys[key] = value
        
        # Merge with new keys
        all_keys = {**existing_keys, **self.api_keys}
        
        # Create complete .env file
        env_content = '''# Image/Video Leak Detection System - API Configuration
# FREE API Keys - No paid services required!

# =============================================================================
# SEARCH ENGINES (Required for web crawling)
# =============================================================================

# Google Custom Search API (FREE: 100 searches/day)
# Get from: https://console.cloud.google.com/apis/credentials
GOOGLE_CUSTOM_SEARCH_API_KEY={google_api}
GOOGLE_CUSTOM_SEARCH_ENGINE_ID={google_search_id}

# Bing Search API (FREE: 1,000 searches/month)  
# Get from: https://portal.azure.com/ → Bing Search v7
BING_SEARCH_API_KEY={bing_api}

# =============================================================================
# SOCIAL MEDIA PLATFORMS (Required for social media crawling)
# =============================================================================

# Reddit API (FREE: 100 requests/minute)
# Get from: https://www.reddit.com/prefs/apps
REDDIT_CLIENT_ID={reddit_id}
REDDIT_CLIENT_SECRET={reddit_secret}

# YouTube Data API (FREE: 10,000 units/day)
# Get from: https://console.cloud.google.com/apis/library/youtube.googleapis.com
YOUTUBE_API_KEY={youtube_api}

# Twitter API v2 Basic (FREE: 500,000 tweets/month)
# Get from: https://developer.twitter.com/
TWITTER_BEARER_TOKEN={twitter_token}

# =============================================================================
# AI/ML SERVICES (Required for face detection and analysis)
# =============================================================================

# Hugging Face Inference API (FREE with rate limits)
# Get from: https://huggingface.co/settings/tokens
HUGGINGFACE_API_TOKEN={huggingface_token}

# Roboflow Inference API (FREE: 1,000 inferences/month)
# Get from: https://roboflow.com/
ROBOFLOW_API_KEY={roboflow_api}

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================

# Environment
ENVIRONMENT=development

# Security
SECRET_KEY=your-super-secret-key-change-this-in-production

# Database
DATABASE_URL=sqlite:///./leak_detection.db

# Upload settings
MAX_FILE_SIZE=100MB
UPLOAD_PATH=./uploads
RESULTS_PATH=./results

# Rate limiting (requests per minute)
RATE_LIMIT_PER_MINUTE=60

# Logging
LOG_LEVEL=INFO
'''.format(
            google_api=all_keys.get('GOOGLE_CUSTOM_SEARCH_API_KEY', ''),
            google_search_id=all_keys.get('GOOGLE_CUSTOM_SEARCH_ENGINE_ID', ''),
            bing_api=all_keys.get('BING_SEARCH_API_KEY', ''),
            reddit_id=all_keys.get('REDDIT_CLIENT_ID', ''),
            reddit_secret=all_keys.get('REDDIT_CLIENT_SECRET', ''),
            youtube_api=all_keys.get('YOUTUBE_API_KEY', ''),
            twitter_token=all_keys.get('TWITTER_BEARER_TOKEN', ''),
            huggingface_token=all_keys.get('HUGGINGFACE_API_TOKEN', ''),
            roboflow_api=all_keys.get('ROBOFLOW_API_KEY', '')
        )
        
        # Ensure backend directory exists
        self.env_file.parent.mkdir(exist_ok=True)
        
        # Write .env file
        with open(self.env_file, 'w') as f:
            f.write(env_content)
        
        print(f"✅ Configuration saved to {self.env_file}")
        print(f"📊 Configured {len([k for k, v in all_keys.items() if v and not k.startswith('#')])} API keys")
        
    def run_setup(self):
        """Run the complete setup process"""
        print_header("🚀 Free API Keys Setup Guide")
        print("This script will help you obtain FREE API keys for the leak detection system.")
        print("All APIs used are FREE TIER - no paid services required!")
        
        print("\n📋 Available APIs to configure:")
        apis = [
            ("Google Custom Search", "Essential for web image search"),
            ("Bing Search", "Alternative image search"),
            ("Reddit API", "Social media content search"),
            ("YouTube API", "Video content search"), 
            ("Hugging Face", "AI/ML models for face detection"),
            ("Twitter API", "Social media monitoring (optional)")
        ]
        
        for i, (name, desc) in enumerate(apis, 1):
            print(f"  {i}. {name} - {desc}")
        
        continue_setup = input("\n🚀 Start setup process? (y/n): ").lower()
        if continue_setup != 'y':
            print("Setup cancelled.")
            return
        
        # Run setup for each API
        try:
            self.google_custom_search_setup()
            self.bing_search_setup()
            self.reddit_api_setup()
            self.youtube_api_setup()
            self.huggingface_setup()
            self.twitter_api_setup()
            
            # Save configuration
            self.save_env_file()
            
            print_header("🎉 Setup Complete!")
            print("Next steps:")
            print("1. Run 'python validate_apis.py' to test your API keys")
            print("2. Start the application with 'python -m app.main'")
            print("3. Visit the API documentation at http://localhost:8000/docs")
            
        except KeyboardInterrupt:
            print("\n\n⏸️  Setup interrupted by user")
        except Exception as e:
            print(f"\n❌ Setup error: {e}")

def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] == '--help':
        print("Free API Keys Setup Guide")
        print("Usage: python setup_free_apis.py")
        print("\nThis script helps you obtain FREE API keys for:")
        print("- Google Custom Search API")
        print("- Bing Search API") 
        print("- Reddit API")
        print("- YouTube Data API")
        print("- Hugging Face API")
        print("- Twitter API v2")
        return
    
    guide = APISetupGuide()
    guide.run_setup()

if __name__ == "__main__":
    main()