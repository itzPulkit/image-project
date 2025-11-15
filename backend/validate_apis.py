#!/usr/bin/env python3
"""
API Validation Script for Image/Video Leak Detection System
Tests all FREE API keys and validates they're working correctly
"""

import asyncio
import aiohttp
import logging
import sys
import json
from typing import Dict, Any

from config import config, get_search_engine_credentials, get_social_media_credentials, get_ai_ml_credentials

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_google_search_api() -> Dict[str, Any]:
    """Test Google Custom Search API"""
    
    creds = get_search_engine_credentials()['google']
    
    if not creds['enabled']:
        return {'status': 'disabled', 'error': 'API key not configured'}
    
    try:
        url = "https://customsearch.googleapis.com/customsearch/v1"
        params = {
            'key': creds['api_key'],
            'cx': creds['search_engine_id'],
            'q': 'test image',
            'searchType': 'image',
            'num': 1
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get('items', [])
                    return {
                        'status': 'success',
                        'results_found': len(items),
                        'quota_remaining': data.get('queries', {}).get('request', [{}])[0].get('totalResults', 'unknown')
                    }
                else:
                    error_data = await response.text()
                    return {'status': 'error', 'error': f"HTTP {response.status}: {error_data}"}
    
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


async def test_bing_search_api() -> Dict[str, Any]:
    """Test Bing Search API"""
    
    creds = get_search_engine_credentials()['bing']
    
    if not creds['enabled']:
        return {'status': 'disabled', 'error': 'API key not configured'}
    
    try:
        url = f"{creds['endpoint']}images/search"
        headers = {'Ocp-Apim-Subscription-Key': creds['api_key']}
        params = {'q': 'test image', 'count': 1}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    images = data.get('value', [])
                    return {
                        'status': 'success',
                        'results_found': len(images),
                        'estimated_matches': data.get('totalEstimatedMatches', 0)
                    }
                else:
                    error_data = await response.text()
                    return {'status': 'error', 'error': f"HTTP {response.status}: {error_data}"}
    
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


async def test_reddit_api() -> Dict[str, Any]:
    """Test Reddit API"""
    
    creds = get_social_media_credentials()['reddit']
    
    if not creds['enabled']:
        return {'status': 'disabled', 'error': 'API credentials not configured'}
    
    try:
        # Reddit OAuth2 token endpoint
        auth_url = "https://www.reddit.com/api/v1/access_token"
        
        import base64
        auth_string = f"{creds['client_id']}:{creds['client_secret']}"
        auth_bytes = base64.b64encode(auth_string.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {auth_bytes}',
            'User-Agent': creds['user_agent']
        }
        
        data = {
            'grant_type': 'client_credentials'
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(auth_url, headers=headers, data=data) as response:
                if response.status == 200:
                    token_data = await response.json()
                    access_token = token_data.get('access_token')
                    
                    # Test API call with token
                    api_url = "https://oauth.reddit.com/r/test/hot"
                    api_headers = {
                        'Authorization': f'Bearer {access_token}',
                        'User-Agent': creds['user_agent']
                    }
                    
                    async with session.get(api_url, headers=api_headers) as api_response:
                        if api_response.status == 200:
                            return {'status': 'success', 'token_obtained': True}
                        else:
                            return {'status': 'error', 'error': f"API call failed: {api_response.status}"}
                else:
                    error_data = await response.text()
                    return {'status': 'error', 'error': f"Authentication failed: {response.status}: {error_data}"}
    
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


async def test_youtube_api() -> Dict[str, Any]:
    """Test YouTube Data API"""
    
    creds = get_social_media_credentials()['youtube']
    
    if not creds['enabled']:
        return {'status': 'disabled', 'error': 'API key not configured'}
    
    try:
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            'key': creds['api_key'],
            'part': 'snippet',
            'q': 'test',
            'maxResults': 1,
            'type': 'video'
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get('items', [])
                    return {
                        'status': 'success',
                        'results_found': len(items),
                        'quota_cost': data.get('pageInfo', {}).get('totalResults', 0)
                    }
                else:
                    error_data = await response.text()
                    return {'status': 'error', 'error': f"HTTP {response.status}: {error_data}"}
    
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


async def test_huggingface_api() -> Dict[str, Any]:
    """Test Hugging Face Inference API"""
    
    creds = get_ai_ml_credentials()['huggingface']
    
    if not creds['enabled']:
        return {'status': 'disabled', 'error': 'API token not configured'}
    
    try:
        # Test with a simple sentiment analysis model (always available)
        url = "https://api-inference.huggingface.co/models/cardiffnlp/twitter-roberta-base-sentiment-latest"
        
        headers = {'Authorization': f'Bearer {creds["token"]}'}
        data = {'inputs': 'This is a test'}
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=data) as response:
                if response.status == 200:
                    result = await response.json()
                    return {'status': 'success', 'model_response': 'working', 'result_type': type(result).__name__}
                elif response.status == 503:
                    return {'status': 'loading', 'error': 'Model is loading, but API key is valid'}
                else:
                    error_data = await response.text()
                    return {'status': 'error', 'error': f"HTTP {response.status}: {error_data}"}
    
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


async def test_twitter_api() -> Dict[str, Any]:
    """Test Twitter API v2"""
    
    creds = get_social_media_credentials()['twitter']
    
    if not creds['enabled']:
        return {'status': 'disabled', 'error': 'Bearer token not configured'}
    
    try:
        url = "https://api.twitter.com/2/tweets/search/recent"
        headers = {'Authorization': f'Bearer {creds["bearer_token"]}'}
        params = {'query': 'test', 'max_results': 10}
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    tweets = data.get('data', [])
                    return {'status': 'success', 'tweets_found': len(tweets)}
                else:
                    error_data = await response.text()
                    return {'status': 'error', 'error': f"HTTP {response.status}: {error_data}"}
    
    except Exception as e:
        return {'status': 'error', 'error': str(e)}


async def validate_all_apis():
    """Run validation tests for all APIs"""
    
    logger.info("🔍 Starting API Validation...")
    logger.info("=" * 60)
    
    # Test all APIs concurrently
    tests = {
        'Google Custom Search': test_google_search_api(),
        'Bing Search': test_bing_search_api(),
        'Reddit API': test_reddit_api(),
        'YouTube API': test_youtube_api(),
        'Hugging Face API': test_huggingface_api(),
        'Twitter API': test_twitter_api()
    }
    
    results = {}
    for name, test_coro in tests.items():
        try:
            result = await test_coro
            results[name] = result
        except Exception as e:
            results[name] = {'status': 'error', 'error': f'Test failed: {str(e)}'}
    
    # Print results
    logger.info("📊 API Validation Results:")
    logger.info("=" * 60)
    
    working_apis = 0
    total_apis = len(results)
    
    for api_name, result in results.items():
        status = result['status']
        
        if status == 'success':
            logger.info(f"✅ {api_name}: Working")
            working_apis += 1
        elif status == 'loading':
            logger.info(f"🔄 {api_name}: Model loading (API key valid)")
            working_apis += 1
        elif status == 'disabled':
            logger.warning(f"❌ {api_name}: Not configured")
        else:
            logger.error(f"❌ {api_name}: {result.get('error', 'Unknown error')}")
    
    logger.info("=" * 60)
    logger.info(f"📈 Summary: {working_apis}/{total_apis} APIs working")
    
    if working_apis >= 3:
        logger.info("🎉 System has enough APIs to function!")
    else:
        logger.warning("⚠️  Need at least 3 working APIs for basic functionality")
    
    # Configuration summary
    config_summary = config.get_config_summary()
    logger.info("=" * 60)
    logger.info("⚙️  Configuration Status:")
    logger.info(f"   Production Ready: {config_summary['production_ready']}")
    logger.info(f"   Missing APIs: {', '.join(config_summary['missing_apis']) if config_summary['missing_apis'] else 'None'}")
    
    return results


def main():
    """Main function to run validation"""
    try:
        results = asyncio.run(validate_all_apis())
        
        # Exit with error code if validation failed
        working_count = sum(1 for r in results.values() if r['status'] in ['success', 'loading'])
        if working_count < 3:
            sys.exit(1)
        else:
            sys.exit(0)
            
    except KeyboardInterrupt:
        logger.info("Validation cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Validation failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()