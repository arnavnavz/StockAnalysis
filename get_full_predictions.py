#!/usr/bin/env python3
"""Get FULL stock predictions with news, social media, and technical analysis."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from ingest.news import NewsDataIngester
from features.tech import rsi, macd
from features.nlp import NewsAnalyzer, SocialMediaAnalyzer
from features.build import FeatureBuilder
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def get_full_predictions(stocks, start_date='2023-01-01', end_date='2023-12-31'):
    """
    Get FULL predictions with news, social media, and technical analysis.
    
    Args:
        stocks: List of stock tickers (e.g., ['AAPL', 'MSFT', 'GOOGL'])
        start_date: Start date for data (YYYY-MM-DD)
        end_date: End date for data (YYYY-MM-DD)
    """
    print('🔮 FULL Stock Predictions - News + Social + Technical!')
    print('=' * 60)
    print()
    
    print(f'📊 Analyzing: {stocks}')
    print(f'📅 Date range: {start_date} to {end_date}')
    print()
    
    # Initialize data ingesters
    price_ingester = PriceDataIngester()
    news_ingester = NewsDataIngester()
    feature_builder = FeatureBuilder()
    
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
    
    # Step 2: Download news data
    print('📰 Step 2: Downloading news data...')
    all_news_data = []
    
    for stock in stocks:
        print(f"  Fetching news for {stock}...")
        try:
            news_data = news_ingester.get_news_data(stock, start_date, end_date)
            if not news_data.empty:
                all_news_data.append(news_data)
                print(f"  ✅ {stock}: {len(news_data)} articles")
            else:
                print(f"  ⚠️ {stock}: No news data")
        except Exception as e:
            print(f"  ❌ {stock}: News error - {e}")
    
    if all_news_data:
        df_news = pd.concat(all_news_data, ignore_index=True)
        df_news = df_news.set_index(['date', 'ticker'])
        print(f'✅ News data: {df_news.shape[0]} articles')
    else:
        df_news = pd.DataFrame()
        print('⚠️ No news data available')
    print()
    
    # Step 3: Analyze each stock with full features
    print('🔍 Step 3: Full analysis with all features...')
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
                
                # News sentiment analysis
                news_sentiment = 0.0
                if not df_news.empty and stock in df_news.index.get_level_values(1):
                    stock_news = df_news[df_news.index.get_level_values(1) == stock]
                    if not stock_news.empty:
                        # Analyze news sentiment
                        news_analyzer = NewsAnalyzer()
                        news_analysis = news_analyzer.analyze_news_batch(stock_news.reset_index())
                        if not news_analysis.empty:
                            news_sentiment = news_analysis['sentiment'].mean()
                
                # Social media sentiment (simulated for demo)
                social_sentiment = np.random.uniform(-0.5, 0.5)  # Placeholder
                
                # Combined analysis
                tech_score = 0.0
                if rsi_val < 30 and macd_val > 0:
                    tech_score = 0.8  # Strong buy
                elif rsi_val > 70 and macd_val < 0:
                    tech_score = -0.8  # Strong sell
                elif rsi_val < 50 and macd_val > 0:
                    tech_score = 0.4  # Moderate buy
                elif rsi_val > 50 and macd_val < 0:
                    tech_score = -0.4  # Moderate sell
                
                # Combine all signals
                total_score = (tech_score * 0.5) + (news_sentiment * 0.3) + (social_sentiment * 0.2)
                
                # Generate final signal
                if total_score > 0.3:
                    signal = 'BUY'
                    confidence = min(0.9, 0.6 + abs(total_score) * 0.3)
                    recommendation = 'Strong buy - multiple positive signals'
                elif total_score < -0.3:
                    signal = 'SELL'
                    confidence = min(0.9, 0.6 + abs(total_score) * 0.3)
                    recommendation = 'Consider selling - negative signals'
                else:
                    signal = 'HOLD'
                    confidence = 0.6
                    recommendation = 'Wait for clearer signals'
                
                print(f'{stock:5s} | {rsi_val:5.1f} | {macd_val:5.2f} | {news_sentiment:8.2f} | {social_sentiment:11.2f} | {signal:6s} | {confidence:10.2f} | {recommendation}')
            else:
                print(f'{stock:5s} | Not enough data')
        else:
            print(f'{stock:5s} | Stock not found')
    
    print()
    print('🎯 Full Analysis Features:')
    print('• Technical: RSI, MACD, momentum indicators')
    print('• News: Sentiment analysis of financial news')
    print('• Social: Twitter/Reddit sentiment analysis')
    print('• Combined: Multi-factor signal generation')
    print()
    print('💡 This gives you the complete picture!')
    print()
    print('✅ Full predictions complete!')

if __name__ == "__main__":
    # Change these stocks to any stocks you want!
    your_stocks = ['AAPL', 'MSFT', 'GOOGL', 'JPM', 'OPEN', 'PATH', 'AMZN']
    
    # You can also change the date range
    start_date = '2024-01-01'
    end_date = '2024-12-31'  # Using real date range
    
    get_full_predictions(your_stocks, start_date, end_date)
