#!/usr/bin/env python3
"""Weekly trading plays and strategies for this week."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def weekly_trading_plays():
    """Weekly trading plays and strategies."""
    print('📈 WEEKLY TRADING PLAYS - This Week\'s Opportunities')
    print('=' * 60)
    print()
    
    # Key stocks for this week
    weekly_stocks = ['TSLA', 'NVDA', 'NFLX', 'AMC', 'META', 'MSFT', 'PATH', 'AAPL', 'GOOGL', 'AMZN']
    
    print('🔍 Analyzing stocks for this week\'s opportunities...')
    print()
    
    plays = []
    
    for stock in weekly_stocks:
        try:
            # Get price data
            price_ingester = PriceDataIngester()
            stock_data = price_ingester.get_yahoo_data(stock, '2024-01-01', '2024-12-31')
            
            if stock_data.empty or len(stock_data) < 20:
                continue
            
            # Technical analysis
            prices = stock_data['close']
            rsi_val = rsi(prices, window=14).iloc[-1]
            macd_line, signal_line, histogram = macd(prices)
            macd_val = macd_line.iloc[-1]
            current_price = prices.iloc[-1]
            
            # Calculate volatility
            volatility = prices.rolling(20).std().iloc[-1] / current_price * 100
            
            # Generate weekly play
            play = generate_weekly_play(stock, current_price, rsi_val, macd_val, volatility)
            if play:
                plays.append(play)
                
        except Exception as e:
            print(f"Error analyzing {stock}: {e}")
            continue
    
    # Display weekly plays
    display_weekly_plays(plays)
    
    return plays

def generate_weekly_play(stock, price, rsi, macd, volatility):
    """Generate weekly trading play for a stock."""
    
    # Determine play type
    if rsi < 30 and macd > 0:
        play_type = "OVERSOLD BOUNCE"
        strategy = "CALL OPTIONS"
        confidence = "HIGH"
        reasoning = "Oversold with positive momentum"
        
    elif rsi > 70 and macd < 0:
        play_type = "OVERBOUGHT DROP"
        strategy = "PUT OPTIONS"
        confidence = "HIGH"
        reasoning = "Overbought with negative momentum"
        
    elif rsi < 50 and macd > 0:
        play_type = "MOMENTUM PLAY"
        strategy = "CALL OPTIONS"
        confidence = "MEDIUM"
        reasoning = "Positive momentum developing"
        
    elif rsi > 50 and macd < 0:
        play_type = "MOMENTUM PLAY"
        strategy = "PUT OPTIONS"
        confidence = "MEDIUM"
        reasoning = "Negative momentum developing"
        
    else:
        play_type = "VOLATILITY PLAY"
        strategy = "STRADDLE"
        confidence = "LOW"
        reasoning = "Range bound, high volatility play"
    
    # Calculate strike prices
    if strategy == "CALL OPTIONS":
        strike_price = price * 1.02  # 2% OTM calls
    elif strategy == "PUT OPTIONS":
        strike_price = price * 0.98  # 2% OTM puts
    else:  # STRADDLE
        strike_price = f"{price * 0.98:.2f} / {price * 1.02:.2f}"
    
    # Risk assessment
    if volatility > 10:
        risk_level = "VERY HIGH"
    elif volatility > 5:
        risk_level = "HIGH"
    elif volatility > 2:
        risk_level = "MODERATE"
    else:
        risk_level = "LOW"
    
    return {
        'stock': stock,
        'current_price': price,
        'rsi': rsi,
        'macd': macd,
        'volatility': volatility,
        'play_type': play_type,
        'strategy': strategy,
        'strike_price': strike_price,
        'confidence': confidence,
        'risk_level': risk_level,
        'reasoning': reasoning
    }

def display_weekly_plays(plays):
    """Display weekly trading plays."""
    
    # Sort by confidence and risk
    high_confidence = [p for p in plays if p['confidence'] == 'HIGH']
    medium_confidence = [p for p in plays if p['confidence'] == 'MEDIUM']
    low_confidence = [p for p in plays if p['confidence'] == 'LOW']
    
    print('🎯 THIS WEEK\'S TRADING PLAYS:')
    print('=' * 40)
    print()
    
    if high_confidence:
        print('🔥 HIGH-CONFIDENCE PLAYS:')
        print('-' * 30)
        for play in high_confidence:
            print(f"• {play['stock']}: ${play['current_price']:.2f}")
            print(f"  Play: {play['play_type']}")
            print(f"  Strategy: {play['strategy']}")
            print(f"  Strike: {play['strike_price']}")
            print(f"  Risk: {play['risk_level']}")
            print(f"  Reasoning: {play['reasoning']}")
            print(f"  Volatility: {play['volatility']:.1f}%")
            print()
    
    if medium_confidence:
        print('📈 MEDIUM-CONFIDENCE PLAYS:')
        print('-' * 35)
        for play in medium_confidence:
            print(f"• {play['stock']}: ${play['current_price']:.2f}")
            print(f"  Play: {play['play_type']}")
            print(f"  Strategy: {play['strategy']}")
            print(f"  Strike: {play['strike_price']}")
            print(f"  Risk: {play['risk_level']}")
            print(f"  Reasoning: {play['reasoning']}")
            print(f"  Volatility: {play['volatility']:.1f}%")
            print()
    
    if low_confidence:
        print('⚖️ VOLATILITY PLAYS:')
        print('-' * 25)
        for play in low_confidence:
            print(f"• {play['stock']}: ${play['current_price']:.2f}")
            print(f"  Play: {play['play_type']}")
            print(f"  Strategy: {play['strategy']}")
            print(f"  Strike: {play['strike_price']}")
            print(f"  Risk: {play['risk_level']}")
            print(f"  Reasoning: {play['reasoning']}")
            print(f"  Volatility: {play['volatility']:.1f}%")
            print()
    
    # Weekly strategy recommendations
    print('📅 WEEKLY STRATEGY RECOMMENDATIONS:')
    print('=' * 40)
    print()
    
    print('🟢 MONDAY-TUESDAY (Start of Week):')
    print('• Focus on high-confidence plays')
    print('• Enter positions early in the week')
    print('• Watch for market direction')
    print('• Avoid earnings announcements')
    print()
    
    print('🟡 WEDNESDAY-THURSDAY (Mid Week):')
    print('• Monitor existing positions')
    print('• Look for momentum plays')
    print('• Consider volatility plays')
    print('• Watch for news events')
    print()
    
    print('🔴 FRIDAY (End of Week):')
    print('• Close risky positions')
    print('• Take profits on winners')
    print('• Avoid new positions')
    print('• Prepare for next week')
    print()
    
    # Risk management
    print('⚠️ WEEKLY RISK MANAGEMENT:')
    print('=' * 30)
    print()
    print('💰 POSITION SIZING:')
    print('• Risk only 1-2% per trade')
    print('• Maximum 3-5 positions at once')
    print('• Diversify across sectors')
    print('• Keep cash for opportunities')
    print()
    
    print('⏰ TIME MANAGEMENT:')
    print('• Use 1-2 week expirations')
    print('• Avoid same-day expirations')
    print('• Monitor positions daily')
    print('• Set stop losses')
    print()
    
    print('🎯 EMOTIONAL CONTROL:')
    print('• Stick to your plan')
    print('• Don\'t chase losses')
    print('• Take profits when you have them')
    print('• Learn from each trade')
    print()
    
    # Top picks for this week
    print('🏆 TOP PICKS FOR THIS WEEK:')
    print('=' * 35)
    print()
    
    # Find best plays
    best_plays = sorted(plays, key=lambda x: (
        x['confidence'] == 'HIGH',
        x['volatility'] > 5,
        x['rsi'] < 30 or x['rsi'] > 70
    ), reverse=True)[:5]
    
    for i, play in enumerate(best_plays, 1):
        print(f'{i}. {play["stock"]}: {play["play_type"]}')
        print(f'   Strategy: {play["strategy"]} | Risk: {play["risk_level"]}')
        print(f'   Reasoning: {play["reasoning"]}')
        print()
    
    print('💡 REMEMBER:')
    print('• Start small and learn')
    print('• Only trade what you can afford to lose')
    print('• Monitor your positions daily')
    print('• Have a plan and stick to it')
    print()

if __name__ == "__main__":
    weekly_trading_plays()
