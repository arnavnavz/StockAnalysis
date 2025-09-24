#!/usr/bin/env python3
"""Options strategies for today's market conditions."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def get_options_strategies():
    """Get options strategies for today's market conditions."""
    print('📈 OPTIONS STRATEGIES - LIVE MARKET ANALYSIS')
    print('=' * 60)
    print()
    
    # Key stocks for options analysis
    options_stocks = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'GME', 'AMC', 'BB']
    
    print('🔍 Analyzing stocks for options opportunities...')
    print()
    
    strategies = []
    
    for stock in options_stocks:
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
            
            # Calculate volatility proxy (20-day rolling std)
            volatility = prices.rolling(20).std().iloc[-1] / current_price * 100
            
            # Generate options strategy
            strategy = generate_options_strategy(stock, current_price, rsi_val, macd_val, volatility)
            if strategy:
                strategies.append(strategy)
                
        except Exception as e:
            print(f"Error analyzing {stock}: {e}")
            continue
    
    # Display strategies
    display_options_strategies(strategies)
    
    return strategies

def generate_options_strategy(stock, price, rsi, macd, volatility):
    """Generate options strategy based on technical analysis."""
    
    # Determine strategy type
    if rsi < 30 and macd > 0:
        # Oversold with momentum - Bullish
        strategy_type = "BULLISH"
        confidence = "HIGH"
        options_strategy = "CALL OPTIONS"
        reasoning = "Oversold with positive momentum"
        
    elif rsi > 70 and macd < 0:
        # Overbought with negative momentum - Bearish
        strategy_type = "BEARISH"
        confidence = "HIGH"
        options_strategy = "PUT OPTIONS"
        reasoning = "Overbought with negative momentum"
        
    elif rsi < 50 and macd > 0:
        # Neutral to bullish
        strategy_type = "BULLISH"
        confidence = "MEDIUM"
        options_strategy = "CALL OPTIONS"
        reasoning = "Positive momentum developing"
        
    elif rsi > 50 and macd < 0:
        # Neutral to bearish
        strategy_type = "BEARISH"
        confidence = "MEDIUM"
        options_strategy = "PUT OPTIONS"
        reasoning = "Negative momentum developing"
        
    else:
        # Neutral - Range bound
        strategy_type = "NEUTRAL"
        confidence = "LOW"
        options_strategy = "STRADDLE/STRANGLE"
        reasoning = "Range bound, high volatility play"
    
    # Calculate strike prices and expiration
    if strategy_type == "BULLISH":
        strike_price = price * 1.02  # 2% OTM calls
        expiration = "1-2 weeks"
        risk_level = "MODERATE"
        
    elif strategy_type == "BEARISH":
        strike_price = price * 0.98  # 2% OTM puts
        expiration = "1-2 weeks"
        risk_level = "MODERATE"
        
    else:  # NEUTRAL
        strike_price = f"{price * 0.98:.2f} / {price * 1.02:.2f}"  # Straddle
        expiration = "1-2 weeks"
        risk_level = "HIGH"
    
    return {
        'stock': stock,
        'current_price': price,
        'rsi': rsi,
        'macd': macd,
        'volatility': volatility,
        'strategy_type': strategy_type,
        'options_strategy': options_strategy,
        'strike_price': strike_price,
        'expiration': expiration,
        'confidence': confidence,
        'risk_level': risk_level,
        'reasoning': reasoning
    }

def display_options_strategies(strategies):
    """Display options strategies."""
    
    # Sort by confidence and strategy type
    bullish = [s for s in strategies if s['strategy_type'] == 'BULLISH']
    bearish = [s for s in strategies if s['strategy_type'] == 'BEARISH']
    neutral = [s for s in strategies if s['strategy_type'] == 'NEUTRAL']
    
    print('🎯 OPTIONS STRATEGIES FOR TODAY:')
    print('=' * 50)
    print()
    
    if bullish:
        print('📈 BULLISH STRATEGIES (CALL OPTIONS):')
        print('-' * 40)
        for strategy in bullish:
            print(f"• {strategy['stock']}: ${strategy['current_price']:.2f}")
            print(f"  Strategy: {strategy['options_strategy']}")
            print(f"  Strike: ${strategy['strike_price']}")
            print(f"  Expiration: {strategy['expiration']}")
            print(f"  Confidence: {strategy['confidence']} | Risk: {strategy['risk_level']}")
            print(f"  Reasoning: {strategy['reasoning']}")
            print(f"  Volatility: {strategy['volatility']:.1f}%")
            print()
    
    if bearish:
        print('📉 BEARISH STRATEGIES (PUT OPTIONS):')
        print('-' * 40)
        for strategy in bearish:
            print(f"• {strategy['stock']}: ${strategy['current_price']:.2f}")
            print(f"  Strategy: {strategy['options_strategy']}")
            print(f"  Strike: ${strategy['strike_price']}")
            print(f"  Expiration: {strategy['expiration']}")
            print(f"  Confidence: {strategy['confidence']} | Risk: {strategy['risk_level']}")
            print(f"  Reasoning: {strategy['reasoning']}")
            print(f"  Volatility: {strategy['volatility']:.1f}%")
            print()
    
    if neutral:
        print('⚖️ NEUTRAL STRATEGIES (VOLATILITY PLAYS):')
        print('-' * 45)
        for strategy in neutral:
            print(f"• {strategy['stock']}: ${strategy['current_price']:.2f}")
            print(f"  Strategy: {strategy['options_strategy']}")
            print(f"  Strike: {strategy['strike_price']}")
            print(f"  Expiration: {strategy['expiration']}")
            print(f"  Confidence: {strategy['confidence']} | Risk: {strategy['risk_level']}")
            print(f"  Reasoning: {strategy['reasoning']}")
            print(f"  Volatility: {strategy['volatility']:.1f}%")
            print()
    
    # Risk warnings
    print('⚠️ RISK WARNINGS:')
    print('-' * 20)
    print('• Options trading involves significant risk')
    print('• Only invest what you can afford to lose')
    print('• Consider your risk tolerance')
    print('• High volatility = Higher risk')
    print('• WSB trending stocks = Extreme volatility')
    print()
    
    # Market timing
    print('⏰ MARKET TIMING:')
    print('-' * 20)
    print('• Best entry: First 30 minutes of market open')
    print('• Avoid: Last 30 minutes of trading day')
    print('• Watch for: Earnings announcements, news events')
    print('• Consider: Market direction')
    print()

if __name__ == "__main__":
    get_options_strategies()
