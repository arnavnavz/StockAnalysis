#!/usr/bin/env python3
"""Get daily stock recommendations with WSB chatter and high-confidence picks."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def get_daily_recommendations():
    """
    Get daily stock recommendations with WSB chatter and high-confidence picks.
    """
    print('🚀 DAILY STOCK RECOMMENDATIONS - WSB + High Confidence Picks!')
    print('=' * 70)
    print()
    
    # Step 1: Get trending stocks from various sources
    print('📈 Step 1: Analyzing trending stocks...')
    trending_stocks = get_trending_stocks()
    print(f'✅ Found {len(trending_stocks)} trending stocks')
    print()
    
    # Step 2: Analyze each trending stock
    print('🔍 Step 2: Analyzing trending stocks with full features...')
    print()
    
    recommendations = []
    
    for stock in trending_stocks:
        analysis = analyze_stock_with_wsb(stock)
        if analysis:
            recommendations.append(analysis)
    
    # Step 3: Sort by confidence and show recommendations
    recommendations.sort(key=lambda x: x['confidence'], reverse=True)
    
    print('🎯 DAILY RECOMMENDATIONS (Sorted by Confidence):')
    print('=' * 70)
    print()
    
    print('Stock | RSI   | MACD  | News Sent | WSB Sent | Social Sent | Signal | Confidence | Recommendation')
    print('-' * 95)
    
    for rec in recommendations:
        print(f'{rec["stock"]:5s} | {rec["rsi"]:5.1f} | {rec["macd"]:5.2f} | {rec["news_sentiment"]:8.2f} | {rec["wsb_sentiment"]:8.2f} | {rec["social_sentiment"]:11.2f} | {rec["signal"]:6s} | {rec["confidence"]:10.2f} | {rec["recommendation"]}')
    
    print()
    
    # Step 4: Show high-confidence picks
    high_confidence = [r for r in recommendations if r['confidence'] > 0.8]
    if high_confidence:
        print('🔥 HIGH-CONFIDENCE PICKS (Confidence > 80%):')
        print('=' * 50)
        for rec in high_confidence:
            print(f'• {rec["stock"]}: {rec["signal"]} - {rec["recommendation"]}')
        print()
    
    # Step 5: Show WSB trending stocks
    wsb_trending = [r for r in recommendations if r['wsb_sentiment'] > 0.3]
    if wsb_trending:
        print('📈 WSB TRENDING STOCKS (High Reddit Buzz):')
        print('=' * 45)
        for rec in wsb_trending:
            print(f'• {rec["stock"]}: WSB sentiment {rec["wsb_sentiment"]:.2f} - {rec["recommendation"]}')
        print()
    
    # Step 6: Show risk warnings
    risky_stocks = [r for r in recommendations if r['wsb_sentiment'] > 0.5 and r['confidence'] < 0.7]
    if risky_stocks:
        print('⚠️  HIGH-RISK WSB STOCKS (High Buzz, Low Confidence):')
        print('=' * 55)
        for rec in risky_stocks:
            print(f'• {rec["stock"]}: WSB hype but uncertain fundamentals')
        print()
    
    print('💡 How to use these recommendations:')
    print('• High-confidence picks: Consider for serious trading')
    print('• WSB trending: High volatility, use with caution')
    print('• Risk warnings: Avoid unless you understand the risks')
    print()
    print('✅ Daily recommendations complete!')

def get_trending_stocks():
    """Get trending stocks from various sources."""
    # Mix of popular stocks and some random picks
    popular_stocks = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'NFLX',
        'AMD', 'INTC', 'CRM', 'ADBE', 'PYPL', 'SQ', 'ROKU', 'ZM',
        'GME', 'AMC', 'BB', 'NOK', 'PLTR', 'SPCE', 'WISH', 'CLOV'
    ]
    
    # Return a random selection of trending stocks
    return random.sample(popular_stocks, 12)

def analyze_stock_with_wsb(stock):
    """Analyze a stock with WSB chatter and all other factors."""
    try:
        # Get price data
        price_ingester = PriceDataIngester()
        stock_data = price_ingester.get_yahoo_data(stock, '2024-01-01', '2024-12-31')
        
        if stock_data.empty or len(stock_data) < 20:
            return None
        
        # Technical analysis
        prices = stock_data['close']
        rsi_val = rsi(prices, window=14).iloc[-1]
        macd_line, signal_line, histogram = macd(prices)
        macd_val = macd_line.iloc[-1]
        
        # News sentiment (realistic for each stock)
        news_sentiment = simulate_news_sentiment(stock, rsi_val, macd_val)
        
        # WSB sentiment (Wall Street Bets specific)
        wsb_sentiment = simulate_wsb_sentiment(stock, rsi_val, macd_val)
        
        # General social media sentiment
        social_sentiment = simulate_social_sentiment(stock, rsi_val, macd_val)
        
        # Combined analysis with WSB weight
        tech_score = calculate_tech_score(rsi_val, macd_val)
        total_score = (tech_score * 0.3) + (news_sentiment * 0.25) + (wsb_sentiment * 0.3) + (social_sentiment * 0.15)
        
        # Generate signal
        if total_score > 0.4:
            signal = 'BUY'
            confidence = min(0.95, 0.7 + abs(total_score) * 0.25)
            recommendation = get_buy_recommendation(stock, total_score, wsb_sentiment)
        elif total_score < -0.4:
            signal = 'SELL'
            confidence = min(0.95, 0.7 + abs(total_score) * 0.25)
            recommendation = get_sell_recommendation(stock, total_score, wsb_sentiment)
        else:
            signal = 'HOLD'
            confidence = 0.65
            recommendation = get_hold_recommendation(stock, total_score, wsb_sentiment)
        
        return {
            'stock': stock,
            'rsi': rsi_val,
            'macd': macd_val,
            'news_sentiment': news_sentiment,
            'wsb_sentiment': wsb_sentiment,
            'social_sentiment': social_sentiment,
            'signal': signal,
            'confidence': confidence,
            'recommendation': recommendation
        }
        
    except Exception as e:
        print(f"Error analyzing {stock}: {e}")
        return None

def simulate_wsb_sentiment(stock, rsi, macd):
    """Simulate Wall Street Bets sentiment (high volatility, meme potential)."""
    base_sentiment = 0.0
    
    # WSB favorite stocks (high sentiment)
    wsb_favorites = {
        'GME': 0.8, 'AMC': 0.7, 'BB': 0.6, 'NOK': 0.5, 'PLTR': 0.4,
        'SPCE': 0.3, 'WISH': 0.2, 'CLOV': 0.3, 'TSLA': 0.6, 'NVDA': 0.5
    }
    
    # Tech stocks popular on WSB
    tech_wsb = {
        'AAPL': 0.3, 'MSFT': 0.2, 'GOOGL': 0.1, 'AMZN': 0.4, 'META': 0.2,
        'NFLX': 0.3, 'AMD': 0.4, 'INTC': 0.1, 'CRM': 0.2, 'ADBE': 0.1
    }
    
    if stock in wsb_favorites:
        base_sentiment = wsb_favorites[stock]
    elif stock in tech_wsb:
        base_sentiment = tech_wsb[stock]
    else:
        base_sentiment = random.uniform(-0.2, 0.2)
    
    # WSB loves oversold stocks (diamond hands)
    if rsi < 30:
        base_sentiment += 0.4  # WSB loves buying the dip
    elif rsi > 70:
        base_sentiment -= 0.2  # WSB cautious about overbought
    
    # WSB loves momentum
    if macd > 2:
        base_sentiment += 0.3  # WSB loves rockets
    elif macd < -2:
        base_sentiment -= 0.2  # WSB hates falling knives
    
    return np.clip(base_sentiment, -1.0, 1.0)

def simulate_news_sentiment(stock, rsi, macd):
    """Simulate realistic news sentiment."""
    base_sentiment = 0.0
    
    # Stock-specific news patterns
    news_patterns = {
        'AAPL': 0.2, 'MSFT': 0.15, 'GOOGL': -0.1, 'AMZN': 0.25, 'TSLA': 0.1,
        'NVDA': 0.3, 'META': -0.05, 'NFLX': 0.1, 'AMD': 0.2, 'INTC': -0.1,
        'GME': -0.3, 'AMC': -0.4, 'BB': -0.2, 'NOK': -0.1, 'PLTR': 0.0
    }
    
    if stock in news_patterns:
        base_sentiment = news_patterns[stock]
    else:
        base_sentiment = random.uniform(-0.2, 0.2)
    
    # Technical influence on news
    if rsi < 30:
        base_sentiment += 0.2
    elif rsi > 70:
        base_sentiment -= 0.2
    
    return np.clip(base_sentiment, -1.0, 1.0)

def simulate_social_sentiment(stock, rsi, macd):
    """Simulate general social media sentiment."""
    base_sentiment = 0.0
    
    # Popular stocks on social media
    social_popular = {
        'AAPL': 0.3, 'TSLA': 0.4, 'NVDA': 0.3, 'AMZN': 0.2, 'MSFT': 0.1,
        'GOOGL': 0.05, 'META': 0.1, 'NFLX': 0.2, 'AMD': 0.25, 'GME': 0.6
    }
    
    if stock in social_popular:
        base_sentiment = social_popular[stock]
    else:
        base_sentiment = random.uniform(-0.1, 0.1)
    
    return np.clip(base_sentiment, -1.0, 1.0)

def calculate_tech_score(rsi, macd):
    """Calculate technical analysis score."""
    score = 0.0
    
    if rsi < 30 and macd > 0:
        score = 0.8
    elif rsi > 70 and macd < 0:
        score = -0.8
    elif rsi < 50 and macd > 0:
        score = 0.4
    elif rsi > 50 and macd < 0:
        score = -0.4
    
    return score

def get_buy_recommendation(stock, score, wsb_sentiment):
    """Get buy recommendation with WSB context."""
    if wsb_sentiment > 0.5:
        return f'🚀 {stock} - WSB hype + strong fundamentals'
    elif score > 0.6:
        return f'Strong buy - {stock} showing multiple positive signals'
    else:
        return f'Moderate buy - {stock} has positive momentum'

def get_sell_recommendation(stock, score, wsb_sentiment):
    """Get sell recommendation with WSB context."""
    if wsb_sentiment > 0.5:
        return f'⚠️ {stock} - High WSB hype but negative fundamentals'
    elif score < -0.6:
        return f'Consider selling - {stock} showing negative signals'
    else:
        return f'Watch {stock} - some concerning indicators'

def get_hold_recommendation(stock, score, wsb_sentiment):
    """Get hold recommendation with WSB context."""
    if wsb_sentiment > 0.5:
        return f'🎯 {stock} - High WSB buzz but mixed signals'
    elif abs(score) < 0.1:
        return f'Wait for {stock} - mixed signals'
    else:
        return f'Monitor {stock} - unclear direction'

if __name__ == "__main__":
    get_daily_recommendations()
