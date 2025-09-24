#!/usr/bin/env python3
"""Setup API keys for the stock analysis system."""

import os
from pathlib import Path

def setup_api_keys():
    """Setup API keys configuration."""
    print('🔑 API KEYS SETUP - Stock Analysis System')
    print('=' * 50)
    print()
    
    print('📋 AVAILABLE API SERVICES:')
    print('-' * 30)
    print()
    
    print('1. 📰 FINNHUB (Recommended for news):')
    print('   • Free tier: 60 calls/minute')
    print('   • Get your key: https://finnhub.io/register')
    print('   • Provides: News, financial data, earnings')
    print('   • Cost: FREE')
    print()
    
    print('2. 📊 POLYGON (Market data):')
    print('   • Free tier: 5 calls/minute')
    print('   • Get your key: https://polygon.io/')
    print('   • Provides: Real-time data, news, options')
    print('   • Cost: FREE (limited)')
    print()
    
    print('3. 🐦 TWITTER (Social sentiment):')
    print('   • Free tier: 2M tweets/month')
    print('   • Get your key: https://developer.twitter.com/')
    print('   • Provides: Social media sentiment')
    print('   • Cost: FREE')
    print()
    
    print('4. 📱 REDDIT (WSB sentiment):')
    print('   • Free tier: 60 requests/minute')
    print('   • Get your key: https://www.reddit.com/prefs/apps')
    print('   • Provides: WallStreetBets sentiment')
    print('   • Cost: FREE')
    print()
    
    print('5. 📰 NEWS API (News sentiment):')
    print('   • Free tier: 1000 requests/day')
    print('   • Get your key: https://newsapi.org/')
    print('   • Provides: News articles and sentiment')
    print('   • Cost: FREE')
    print()
    
    print('6. 📈 ALPHA VANTAGE (Fundamental data):')
    print('   • Free tier: 5 calls/minute')
    print('   • Get your key: https://www.alphavantage.co/')
    print('   • Provides: Financial statements, earnings')
    print('   • Cost: FREE')
    print()
    
    print('🚀 QUICK START GUIDE:')
    print('=' * 25)
    print()
    
    print('STEP 1: Get Finnhub API Key (Recommended)')
    print('-' * 45)
    print('1. Go to: https://finnhub.io/register')
    print('2. Sign up for free account')
    print('3. Copy your API key')
    print('4. Paste it in the .env file')
    print()
    
    print('STEP 2: Configure the system')
    print('-' * 35)
    print('1. Copy config_template.env to .env')
    print('2. Add your API keys')
    print('3. Enable the services you want')
    print('4. Run the system')
    print()
    
    print('STEP 3: Test the configuration')
    print('-' * 35)
    print('1. Run: python3 test_api_keys.py')
    print('2. Check if APIs are working')
    print('3. Start using real data!')
    print()
    
    # Create .env file if it doesn't exist
    env_file = Path('.env')
    if not env_file.exists():
        print('📝 CREATING .env FILE...')
        print('-' * 25)
        
        # Copy template to .env
        template_file = Path('config_template.env')
        if template_file.exists():
            with open(template_file, 'r') as f:
                content = f.read()
            
            with open(env_file, 'w') as f:
                f.write(content)
            
            print('✅ Created .env file from template')
            print('📝 Edit .env file to add your API keys')
        else:
            print('❌ Template file not found')
    else:
        print('✅ .env file already exists')
    
    print()
    print('💡 NEXT STEPS:')
    print('=' * 20)
    print('1. Get your Finnhub API key (free)')
    print('2. Edit the .env file with your keys')
    print('3. Run: python3 test_api_keys.py')
    print('4. Start using real news and social data!')
    print()
    
    print('🎯 RECOMMENDED START:')
    print('=' * 25)
    print('• Start with Finnhub (news data)')
    print('• Add Reddit (WSB sentiment)')
    print('• Add Twitter (social sentiment)')
    print('• This gives you the most value')
    print()

if __name__ == "__main__":
    setup_api_keys()
