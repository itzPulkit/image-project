"""
Configuration Manager for Image/Video Leak Detection System
Handles all FREE API keys and environment settings
"""

import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv
import logging

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)


class APIConfig:
    """Configuration class for all FREE APIs"""
    
    def __init__(self):
        # Search Engine APIs
        self.google_api_key = os.getenv('GOOGLE_CUSTOM_SEARCH_API_KEY')
        self.google_search_engine_id = os.getenv('GOOGLE_CUSTOM_SEARCH_ENGINE_ID')
        self.bing_api_key = os.getenv('BING_SEARCH_API_KEY')
        self.bing_endpoint = os.getenv('BING_SEARCH_ENDPOINT', 'https://api.bing.microsoft.com/v7.0/')
        self.duckduckgo_enabled = os.getenv('DUCKDUCKGO_API_ENABLED', 'true').lower() == 'true'
        
        # Social Media APIs
        self.reddit_client_id = os.getenv('REDDIT_CLIENT_ID')
        self.reddit_client_secret = os.getenv('REDDIT_CLIENT_SECRET')
        self.reddit_user_agent = os.getenv('REDDIT_USER_AGENT', 'ImageLeakDetector/1.0')
        self.youtube_api_key = os.getenv('YOUTUBE_API_KEY')
        self.twitter_bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
        
        # AI/ML Services
        self.huggingface_token = os.getenv('HUGGINGFACE_API_TOKEN')
        self.roboflow_api_key = os.getenv('ROBOFLOW_API_KEY')
        self.roboflow_project_name = os.getenv('ROBOFLOW_PROJECT_NAME')
        self.anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')
        
        # Utility Services
        self.pastebin_api_key = os.getenv('PASTEBIN_API_KEY')
        self.pastebin_user_key = os.getenv('PASTEBIN_USER_KEY')
        self.github_token = os.getenv('GITHUB_TOKEN')
        
        # Application Settings
        self.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-this')
        self.database_url = os.getenv('DATABASE_URL', 'sqlite:///app.db')
        self.api_rate_limit = int(os.getenv('API_RATE_LIMIT_PER_MINUTE', '100'))
        self.max_upload_size_mb = int(os.getenv('MAX_UPLOAD_SIZE_MB', '50'))
        self.log_level = os.getenv('LOG_LEVEL', 'INFO')
        
    def validate_essential_apis(self) -> Dict[str, bool]:
        """Validate that essential API keys are configured"""
        validation_results = {
            'google_search': bool(self.google_api_key and self.google_search_engine_id),
            'reddit': bool(self.reddit_client_id and self.reddit_client_secret),
            'huggingface': bool(self.huggingface_token),
            'youtube': bool(self.youtube_api_key),
            'bing': bool(self.bing_api_key),
            'duckduckgo': self.duckduckgo_enabled,  # Always available
        }
        
        return validation_results
    
    def get_missing_apis(self) -> list:
        """Get list of missing essential API configurations"""
        validation = self.validate_essential_apis()
        missing = [api for api, configured in validation.items() if not configured]
        return missing
    
    def is_production_ready(self) -> bool:
        """Check if configuration is ready for production use"""
        essential_apis = ['google_search', 'reddit', 'huggingface']
        validation = self.validate_essential_apis()
        
        for api in essential_apis:
            if not validation.get(api, False):
                return False
        
        return True
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Get configuration summary (without sensitive data)"""
        validation = self.validate_essential_apis()
        
        return {
            'api_status': validation,
            'missing_apis': self.get_missing_apis(),
            'production_ready': self.is_production_ready(),
            'rate_limit': self.api_rate_limit,
            'max_upload_size_mb': self.max_upload_size_mb,
            'log_level': self.log_level,
            'total_configured_apis': sum(validation.values()),
            'total_available_apis': len(validation)
        }


# Global configuration instance
config = APIConfig()


def get_search_engine_credentials():
    """Get search engine API credentials"""
    return {
        'google': {
            'api_key': config.google_api_key,
            'search_engine_id': config.google_search_engine_id,
            'enabled': bool(config.google_api_key and config.google_search_engine_id)
        },
        'bing': {
            'api_key': config.bing_api_key,
            'endpoint': config.bing_endpoint,
            'enabled': bool(config.bing_api_key)
        },
        'duckduckgo': {
            'enabled': config.duckduckgo_enabled
        }
    }


def get_social_media_credentials():
    """Get social media API credentials"""
    return {
        'reddit': {
            'client_id': config.reddit_client_id,
            'client_secret': config.reddit_client_secret,
            'user_agent': config.reddit_user_agent,
            'enabled': bool(config.reddit_client_id and config.reddit_client_secret)
        },
        'youtube': {
            'api_key': config.youtube_api_key,
            'enabled': bool(config.youtube_api_key)
        },
        'twitter': {
            'bearer_token': config.twitter_bearer_token,
            'enabled': bool(config.twitter_bearer_token)
        }
    }


def get_ai_ml_credentials():
    """Get AI/ML service credentials"""
    return {
        'huggingface': {
            'token': config.huggingface_token,
            'enabled': bool(config.huggingface_token)
        },
        'roboflow': {
            'api_key': config.roboflow_api_key,
            'project_name': config.roboflow_project_name,
            'enabled': bool(config.roboflow_api_key and config.roboflow_project_name)
        },
        'anthropic': {
            'api_key': config.anthropic_api_key,
            'enabled': bool(config.anthropic_api_key)
        }
    }


def log_configuration_status():
    """Log current configuration status"""
    summary = config.get_config_summary()
    
    logger.info("🔧 API Configuration Status:")
    logger.info(f"  📊 Configured APIs: {summary['total_configured_apis']}/{summary['total_available_apis']}")
    logger.info(f"  🚀 Production Ready: {summary['production_ready']}")
    
    if summary['missing_apis']:
        logger.warning(f"  ⚠️  Missing APIs: {', '.join(summary['missing_apis'])}")
    
    for api, status in summary['api_status'].items():
        status_icon = "✅" if status else "❌"
        logger.info(f"  {status_icon} {api.replace('_', ' ').title()}")


# Auto-log configuration on import
if __name__ != "__main__":
    log_configuration_status()