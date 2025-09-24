#!/usr/bin/env python3
"""Test API keys configuration for the stock analysis system."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_api_keys():
    """Test API keys configuration."""
    print('🔑 TESTING API KEYS - Stock Analysis System')
    print('=' * 50)
    print()
    
    # Check if .env file exists
    env_file = Path('.env')
    if not env_file.exists():
        print('❌ .env file not found!')
        print('📝 Please run: python3 setup_api_keys.py')
        print('📝 Then edit .env file with your API keys')
        return
    
    print('✅ .env file found')
    print()
    
    # Test Finnhub API
    print('📰 TESTING FINNHUB API:')
    print('-' * 25)
    finnhub_key = os.getenv('FINNHUB_API_KEY')
    if finnhub_key and finnhub_key != 'your_finnhub_api_key_here':
        print('✅ Finnhub API key configured')
        print('🔍 Testing Finnhub connection...')
        try:
            import requests
            url = f"https://finnhub.io/api/v1/quote?symbol=AAPL&token={finnhub_key}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                print('✅ Finnhub API working!')
                print('📊 Can fetch real-time data')
            else:
                print('❌ Finnhub API error:', response.status_code)
        except Exception as e:
            print('❌ Finnhub API error:', str(e))
    else:
        print('❌ Finnhub API key not configured')
        print('📝 Get your free key at: https://finnhub.io/register')
    print()
    
    # Test Polygon API
    print('📊 TESTING POLYGON API:')
    print('-' * 25)
    polygon_key = os.getenv('POLYGON_API_KEY')
    if polygon_key and polygon_key != 'your_polygon_api_key_here':
        print('✅ Polygon API key configured')
        print('🔍 Testing Polygon connection...')
        try:
            import requests
            url = f"https://api.polygon.io/v1/meta/symbols/AAPL?apikey={polygon_key}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                print('✅ Polygon API working!')
                print('📊 Can fetch market data')
            else:
                print('❌ Polygon API error:', response.status_code)
        except Exception as e:
            print('❌ Polygon API error:', str(e))
    else:
        print('❌ Polygon API key not configured')
        print('📝 Get your free key at: https://polygon.io/')
    print()
    
    # Test Twitter API
    print('🐦 TESTING TWITTER API:')
    print('-' * 25)
    twitter_key = os.getenv('TWITTER_API_KEY')
    if twitter_key and twitter_key != 'your_twitter_api_key_here':
        print('✅ Twitter API key configured')
        print('🔍 Twitter API ready for social sentiment')
    else:
        print('❌ Twitter API key not configured')
        print('📝 Get your key at: https://developer.twitter.com/')
    print()
    
    # Test Reddit API
    print('📱 TESTING REDDIT API:')
    print('-' * 25)
    reddit_client_id = os.getenv('REDDIT_CLIENT_ID')
    if reddit_client_id and reddit_client_id != 'your_reddit_client_id_here':
        print('✅ Reddit API key configured')
        print('🔍 Reddit API ready for WSB sentiment')
    else:
        print('❌ Reddit API key not configured')
        print('📝 Get your key at: https://www.reddit.com/prefs/apps')
    print()
    
    # Test News API
    print('📰 TESTING NEWS API:')
    print('-' * 25)
    news_key = os.getenv('NEWS_API_KEY')
    if news_key and news_key != 'your_news_api_key_here':
        print('✅ News API key configured')
        print('🔍 News API ready for sentiment analysis')
    else:
        print('❌ News API key not configured')
        print('📝 Get your free key at: https://newsapi.org/')
    print()
    
    # Test Alpha Vantage API
    print('📈 TESTING ALPHA VANTAGE API:')
    print('-' * 30)
    alpha_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    if alpha_key and alpha_key != 'your_alpha_vantage_api_key_here':
        print('✅ Alpha Vantage API key configured')
        print('🔍 Alpha Vantage API ready for fundamental data')
    else:
        print('❌ Alpha Vantage API key not configured')
        print('📝 Get your free key at: https://www.alphavantage.co/')
    print()
    
    # Summary
    print('📋 CONFIGURATION SUMMARY:')
    print('=' * 30)
    print()
    
    configured_apis = []
    if finnhub_key and finnhub_key != 'your_finnhub_api_key_here':
        configured_apis.append('Finnhub')
    if polygon_key and polygon_key != 'your_polygon_api_key_here':
        configured_apis.append('Polygon')
    if twitter_key and twitter_key != 'your_twitter_api_key_here':
        configured_apis.append('Twitter')
    if reddit_client_id and reddit_client_id != 'your_reddit_client_id_here':
        configured_apis.append('Reddit')
    if news_key and news_key != 'your_news_api_key_here':
        configured_apis.append('News API')
    if alpha_key and alpha_key != 'your_alpha_vantage_api_key_here':
        configured_apis.append('Alpha Vantage')
    
    if configured_apis:
        print('✅ Configured APIs:')
        for api in configured_apis:
            print(f'   • {api}')
        print()
        print('🚀 You can now use real data!')
        print('📊 Run your analysis with real news and social data')
    else:
        print('❌ No APIs configured')
        print('📝 Please add your API keys to .env file')
        print('🔑 Start with Finnhub (free and easy)')
    
    print()
    print('💡 NEXT STEPS:')
    print('=' * 20)
    print('1. Add your API keys to .env file')
    print('2. Run this test again')
    print('3. Start using real data in your analysis')
    print('4. Enjoy professional-grade stock analysis!')

if __name__ == "__main__":
    test_api_keys()
