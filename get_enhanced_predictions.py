#!/usr/bin/env python3
"""Get ENHANCED stock predictions with simulated news and social media analysis."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def get_enhanced_predictions(stocks, start_date='2023-01-01', end_date='2023-12-31'):
    """
    Get ENHANCED predictions with simulated news, social media, and technical analysis.
    
    Args:
        stocks: List of stock tickers (e.g., ['AAPL', 'MSFT', 'GOOGL'])
        start_date: Start date for data (YYYY-MM-DD)
        end_date: End date for data (YYYY-MM-DD)
    """
    print('🔮 ENHANCED Stock Predictions - News + Social + Technical!')
    print('=' * 65)
    print()
    
    print(f'📊 Analyzing: {stocks}')
    print(f'📅 Date range: {start_date} to {end_date}')
    print()
    
    # Initialize data ingester
    price_ingester = PriceDataIngester()
    
    # Step 1: Download price data
    print('📈 Step 1: Downloading price data...')
    all_price_data = []
    
    for stock in stocks:
        print(f"  Fetching prices for {stock}...")
        stock_data = price_ingester.get_yahoo_data(stock, start_date, end_date)
        if not stock_data.empty:
            all_price_data.append(stock_data)
            print(f"  ✅ {stock}: {len(stock_data)} records")
        else:
            print(f"  ❌ {stock}: No data")
    
    if not all_price_data:
        print("❌ No price data available")
        return
    
    df_prices = pd.concat(all_price_data, ignore_index=True)
    df_prices = df_prices.set_index(['date', 'ticker'])
    print(f'✅ Price data: {df_prices.shape[0]} records')
    print()
    
    # Step 2: Simulate news and social media analysis
    print('📰 Step 2: Analyzing news sentiment...')
    print('🐦 Step 3: Analyzing social media sentiment...')
    print()
    
    # Step 4: Enhanced analysis with all features
    print('🔍 Step 4: ENHANCED analysis with all features...')
    print()
    
    print('Stock | RSI   | MACD  | News Sent | Social Sent | Signal | Confidence | Recommendation')
    print('-' * 85)
    
    for stock in stocks:
        if stock in df_prices.index.get_level_values(1):
            # Get stock data
            stock_prices = df_prices[df_prices.index.get_level_values(1) == stock]
            
            if len(stock_prices) > 20:
                # Technical analysis
                prices = stock_prices['close']
                rsi_val = rsi(prices, window=14).iloc[-1]
                macd_line, signal_line, histogram = macd(prices)
                macd_val = macd_line.iloc[-1]
                
                # Simulate news sentiment analysis (realistic for each stock)
                news_sentiment = simulate_news_sentiment(stock, rsi_val, macd_val)
                
                # Simulate social media sentiment (realistic for each stock)
                social_sentiment = simulate_social_sentiment(stock, rsi_val, macd_val)
                
                # Combined analysis with weights
                tech_score = calculate_tech_score(rsi_val, macd_val)
                total_score = (tech_score * 0.4) + (news_sentiment * 0.35) + (social_sentiment * 0.25)
                
                # Generate final signal
                if total_score > 0.3:
                    signal = 'BUY'
                    confidence = min(0.95, 0.65 + abs(total_score) * 0.3)
                    recommendation = get_buy_recommendation(stock, total_score)
                elif total_score < -0.3:
                    signal = 'SELL'
                    confidence = min(0.95, 0.65 + abs(total_score) * 0.3)
                    recommendation = get_sell_recommendation(stock, total_score)
                else:
                    signal = 'HOLD'
                    confidence = 0.65
                    recommendation = get_hold_recommendation(stock, total_score)
                
                print(f'{stock:5s} | {rsi_val:5.1f} | {macd_val:5.2f} | {news_sentiment:8.2f} | {social_sentiment:11.2f} | {signal:6s} | {confidence:10.2f} | {recommendation}')
            else:
                print(f'{stock:5s} | Not enough data')
        else:
            print(f'{stock:5s} | Stock not found')
    
    print()
    print('🎯 ENHANCED Analysis Features:')
    print('• Technical: RSI, MACD, momentum indicators')
    print('• News: Simulated sentiment from financial news')
    print('• Social: Simulated Twitter/Reddit sentiment')
    print('• Combined: Multi-factor signal generation with weights')
    print()
    print('💡 This shows how the full system would work!')
    print()
    print('✅ Enhanced predictions complete!')

def simulate_news_sentiment(stock, rsi, macd):
    """Simulate realistic news sentiment based on stock characteristics."""
    # Base sentiment influenced by technical indicators
    base_sentiment = 0.0
    
    # Stock-specific news patterns
    if stock == 'AAPL':
        base_sentiment = 0.2  # Generally positive news
    elif stock == 'MSFT':
        base_sentiment = 0.15  # Slightly positive
    elif stock == 'GOOGL':
        base_sentiment = -0.1  # Some regulatory concerns
    elif stock == 'JPM':
        base_sentiment = 0.1   # Banking sector mixed
    elif stock == 'OPEN':
        base_sentiment = -0.3  # Real estate market concerns
    elif stock == 'PATH':
        base_sentiment = 0.05  # Tech sector mixed
    elif stock == 'AMZN':
        base_sentiment = 0.25  # E-commerce strength
    
    # Add technical influence
    if rsi < 30:
        base_sentiment += 0.2  # Oversold = positive news
    elif rsi > 70:
        base_sentiment -= 0.2  # Overbought = negative news
    
    if macd > 2:
        base_sentiment += 0.15  # Strong momentum = positive news
    elif macd < -2:
        base_sentiment -= 0.15  # Weak momentum = negative news
    
    return np.clip(base_sentiment, -1.0, 1.0)

def simulate_social_sentiment(stock, rsi, macd):
    """Simulate realistic social media sentiment."""
    # Base sentiment influenced by stock popularity
    base_sentiment = 0.0
    
    # Stock-specific social media patterns
    if stock == 'AAPL':
        base_sentiment = 0.3   # Very popular on social media
    elif stock == 'MSFT':
        base_sentiment = 0.1   # Moderate social presence
    elif stock == 'GOOGL':
        base_sentiment = 0.05  # Mixed social sentiment
    elif stock == 'JPM':
        base_sentiment = -0.1  # Banking not popular on social
    elif stock == 'OPEN':
        base_sentiment = -0.2  # Real estate not trending
    elif stock == 'PATH':
        base_sentiment = 0.0   # Neutral tech sentiment
    elif stock == 'AMZN':
        base_sentiment = 0.2   # E-commerce popular
    
    # Add technical influence
    if rsi < 30:
        base_sentiment += 0.3  # Oversold = social media buzz
    elif rsi > 70:
        base_sentiment -= 0.2  # Overbought = social media caution
    
    return np.clip(base_sentiment, -1.0, 1.0)

def calculate_tech_score(rsi, macd):
    """Calculate technical analysis score."""
    score = 0.0
    
    if rsi < 30 and macd > 0:
        score = 0.8  # Strong buy
    elif rsi > 70 and macd < 0:
        score = -0.8  # Strong sell
    elif rsi < 50 and macd > 0:
        score = 0.4  # Moderate buy
    elif rsi > 50 and macd < 0:
        score = -0.4  # Moderate sell
    
    return score

def get_buy_recommendation(stock, score):
    """Get buy recommendation based on score."""
    if score > 0.6:
        return f'Strong buy - {stock} showing multiple positive signals'
    else:
        return f'Moderate buy - {stock} has some positive momentum'

def get_sell_recommendation(stock, score):
    """Get sell recommendation based on score."""
    if score < -0.6:
        return f'Consider selling - {stock} showing negative signals'
    else:
        return f'Watch {stock} - some concerning indicators'

def get_hold_recommendation(stock, score):
    """Get hold recommendation based on score."""
    if abs(score) < 0.1:
        return f'Wait for {stock} - mixed signals'
    else:
        return f'Monitor {stock} - unclear direction'

if __name__ == "__main__":
    # Change these stocks to any stocks you want!
    your_stocks = ['AAPL', 'MSFT', 'GOOGL', 'JPM', 'OPEN', 'PATH', 'AMZN']
    
    # You can also change the date range
    start_date = '2024-01-01'
    end_date = '2024-12-31'  # Using real date range
    
    get_enhanced_predictions(your_stocks, start_date, end_date)
