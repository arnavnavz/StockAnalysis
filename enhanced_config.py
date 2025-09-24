#!/usr/bin/env python3
"""Enhanced configuration system with API keys."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class EnhancedConfig:
    """Enhanced configuration with API keys."""
    
    def __init__(self):
        """Initialize configuration."""
        self.load_config()
    
    def load_config(self):
        """Load configuration from environment variables."""
        
        # API Keys
        self.finnhub_api_key = os.getenv('FINNHUB_API_KEY', '')
        self.polygon_api_key = os.getenv('POLYGON_API_KEY', '')
        self.twitter_api_key = os.getenv('TWITTER_API_KEY', '')
        self.twitter_api_secret = os.getenv('TWITTER_API_SECRET', '')
        self.twitter_access_token = os.getenv('TWITTER_ACCESS_TOKEN', '')
        self.twitter_access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET', '')
        self.reddit_client_id = os.getenv('REDDIT_CLIENT_ID', '')
        self.reddit_client_secret = os.getenv('REDDIT_CLIENT_SECRET', '')
        self.reddit_user_agent = os.getenv('REDDIT_USER_AGENT', '')
        self.news_api_key = os.getenv('NEWS_API_KEY', '')
        self.alpha_vantage_api_key = os.getenv('ALPHA_VANTAGE_API_KEY', '')
        
        # Feature flags
        self.enable_finnhub = os.getenv('ENABLE_FINNHUB', 'true').lower() == 'true'
        self.enable_polygon = os.getenv('ENABLE_POLYGON', 'false').lower() == 'true'
        self.enable_twitter = os.getenv('ENABLE_TWITTER', 'false').lower() == 'true'
        self.enable_reddit = os.getenv('ENABLE_REDDIT', 'false').lower() == 'true'
        self.enable_news_api = os.getenv('ENABLE_NEWS_API', 'false').lower() == 'true'
        self.enable_alpha_vantage = os.getenv('ENABLE_ALPHA_VANTAGE', 'false').lower() == 'true'
        
        # Refresh intervals
        self.price_data_refresh = int(os.getenv('PRICE_DATA_REFRESH', '60'))
        self.news_data_refresh = int(os.getenv('NEWS_DATA_REFRESH', '30'))
        self.social_data_refresh = int(os.getenv('SOCIAL_DATA_REFRESH', '15'))
        
        # Risk management
        self.max_position_size = float(os.getenv('MAX_POSITION_SIZE', '0.02'))
        self.stop_loss_percentage = float(os.getenv('STOP_LOSS_PERCENTAGE', '0.10'))
        self.take_profit_percentage = float(os.getenv('TAKE_PROFIT_PERCENTAGE', '0.20'))
    
    def get_available_data_sources(self):
        """Get list of available data sources."""
        sources = []
        
        if self.enable_finnhub and self.finnhub_api_key:
            sources.append('Finnhub (News & Financial Data)')
        
        if self.enable_polygon and self.polygon_api_key:
            sources.append('Polygon (Market Data)')
        
        if self.enable_twitter and self.twitter_api_key:
            sources.append('Twitter (Social Sentiment)')
        
        if self.enable_reddit and self.reddit_client_id:
            sources.append('Reddit (WSB Sentiment)')
        
        if self.enable_news_api and self.news_api_key:
            sources.append('News API (News Sentiment)')
        
        if self.enable_alpha_vantage and self.alpha_vantage_api_key:
            sources.append('Alpha Vantage (Fundamental Data)')
        
        return sources
    
    def is_finnhub_available(self):
        """Check if Finnhub is available."""
        return self.enable_finnhub and self.finnhub_api_key and self.finnhub_api_key != 'your_finnhub_api_key_here'
    
    def is_polygon_available(self):
        """Check if Polygon is available."""
        return self.enable_polygon and self.polygon_api_key and self.polygon_api_key != 'your_polygon_api_key_here'
    
    def is_twitter_available(self):
        """Check if Twitter is available."""
        return (self.enable_twitter and 
                self.twitter_api_key and 
                self.twitter_api_key != 'your_twitter_api_key_here' and
                self.twitter_api_secret and
                self.twitter_access_token and
                self.twitter_access_token_secret)
    
    def is_reddit_available(self):
        """Check if Reddit is available."""
        return (self.enable_reddit and 
                self.reddit_client_id and 
                self.reddit_client_id != 'your_reddit_client_id_here' and
                self.reddit_client_secret and
                self.reddit_user_agent)
    
    def is_news_api_available(self):
        """Check if News API is available."""
        return self.enable_news_api and self.news_api_key and self.news_api_key != 'your_news_api_key_here'
    
    def is_alpha_vantage_available(self):
        """Check if Alpha Vantage is available."""
        return self.enable_alpha_vantage and self.alpha_vantage_api_key and self.alpha_vantage_api_key != 'your_alpha_vantage_api_key_here'
    
    def get_config_summary(self):
        """Get configuration summary."""
        summary = {
            'available_sources': self.get_available_data_sources(),
            'finnhub_available': self.is_finnhub_available(),
            'polygon_available': self.is_polygon_available(),
            'twitter_available': self.is_twitter_available(),
            'reddit_available': self.is_reddit_available(),
            'news_api_available': self.is_news_api_available(),
            'alpha_vantage_available': self.is_alpha_vantage_available(),
            'total_sources': len(self.get_available_data_sources())
        }
        return summary

def print_config_status():
    """Print configuration status."""
    print('🔧 ENHANCED CONFIGURATION STATUS')
    print('=' * 40)
    print()
    
    config = EnhancedConfig()
    summary = config.get_config_summary()
    
    print('📊 AVAILABLE DATA SOURCES:')
    print('-' * 30)
    if summary['available_sources']:
        for source in summary['available_sources']:
            print(f'✅ {source}')
    else:
        print('❌ No data sources configured')
        print('📝 Run: python3 setup_api_keys.py')
    print()
    
    print('🔍 DETAILED STATUS:')
    print('-' * 20)
    print(f'Finnhub: {"✅ Available" if summary["finnhub_available"] else "❌ Not configured"}')
    print(f'Polygon: {"✅ Available" if summary["polygon_available"] else "❌ Not configured"}')
    print(f'Twitter: {"✅ Available" if summary["twitter_available"] else "❌ Not configured"}')
    print(f'Reddit: {"✅ Available" if summary["reddit_available"] else "❌ Not configured"}')
    print(f'News API: {"✅ Available" if summary["news_api_available"] else "❌ Not configured"}')
    print(f'Alpha Vantage: {"✅ Available" if summary["alpha_vantage_available"] else "❌ Not configured"}')
    print()
    
    print(f'📈 TOTAL SOURCES: {summary["total_sources"]}/6')
    print()
    
    if summary['total_sources'] > 0:
        print('🚀 SYSTEM READY!')
        print('You can now use real data sources')
        print('Run your analysis with enhanced data')
    else:
        print('⚠️ SYSTEM LIMITED')
        print('Only using simulated data')
        print('Add API keys for real data')

if __name__ == "__main__":
    print_config_status()
