#!/usr/bin/env python3
"""Configure Finnhub API key in the system."""

import os
from pathlib import Path

def configure_finnhub():
    """Configure Finnhub API key."""
    print('🔑 CONFIGURING FINNHUB API KEY')
    print('=' * 40)
    print()
    
    # Check if .env file exists
    env_file = Path('.env')
    if not env_file.exists():
        print('❌ .env file not found!')
        print('📝 Creating .env file from template...')
        
        # Copy template to .env
        template_file = Path('config_template.env')
        if template_file.exists():
            with open(template_file, 'r') as f:
                content = f.read()
            
            with open(env_file, 'w') as f:
                f.write(content)
            
            print('✅ .env file created from template')
        else:
            print('❌ Template file not found')
            return
    else:
        print('✅ .env file found')
    
    print()
    print('📝 HOW TO ADD YOUR FINNHUB API KEY:')
    print('=' * 40)
    print()
    print('1. Open the .env file in your text editor')
    print('2. Find this line:')
    print('   FINNHUB_API_KEY=your_finnhub_api_key_here')
    print()
    print('3. Replace "your_finnhub_api_key_here" with your actual API key')
    print('   Example:')
    print('   FINNHUB_API_KEY=abc123def456ghi789')
    print()
    print('4. Save the file')
    print('5. Run: python3 test_api_keys.py')
    print()
    
    print('🔍 CURRENT .env FILE LOCATION:')
    print('-' * 35)
    print(f'File: {env_file.absolute()}')
    print()
    
    print('📋 STEPS TO CONFIGURE:')
    print('-' * 25)
    print('1. Open the .env file')
    print('2. Find FINNHUB_API_KEY line')
    print('3. Replace with your actual key')
    print('4. Save the file')
    print('5. Test with: python3 test_api_keys.py')
    print()
    
    print('💡 EXAMPLE CONFIGURATION:')
    print('-' * 30)
    print('Before:')
    print('FINNHUB_API_KEY=your_finnhub_api_key_here')
    print()
    print('After (with your real key):')
    print('FINNHUB_API_KEY=abc123def456ghi789')
    print()
    
    print('⚠️ IMPORTANT NOTES:')
    print('-' * 20)
    print('• Keep your API key private')
    print('• Don\'t share it with anyone')
    print('• Don\'t commit it to version control')
    print('• The .env file is already in .gitignore')
    print()
    
    print('🚀 AFTER CONFIGURING:')
    print('-' * 25)
    print('• Run: python3 test_api_keys.py')
    print('• Check if Finnhub is working')
    print('• Start using real news data!')
    print('• Your analysis will be much more accurate')
    print()
    
    print('📊 WHAT FINNHUB GIVES YOU:')
    print('-' * 30)
    print('• Real-time news sentiment')
    print('• Financial data and earnings')
    print('• Company information')
    print('• Market data')
    print('• Professional-grade analysis')
    print()
    
    print('🎯 NEXT STEPS:')
    print('=' * 20)
    print('1. Edit the .env file with your Finnhub key')
    print('2. Run: python3 test_api_keys.py')
    print('3. Start using real data in your analysis!')
    print('4. Enjoy professional-grade stock analysis!')

if __name__ == "__main__":
    configure_finnhub()
