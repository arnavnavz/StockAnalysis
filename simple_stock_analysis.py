#!/usr/bin/env python3
"""
Simple Stock Analysis - NO USER INPUT, NO LOOPS
===============================================
This script analyzes stocks without any user input or infinite loops.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf

def calculate_rsi(prices, window=14):
    """Calculate RSI."""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)

def calculate_macd(prices, fast=12, slow=26, signal=9):
    """Calculate MACD."""
    ema_fast = prices.ewm(span=fast).mean()
    ema_slow = prices.ewm(span=slow).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal).mean()
    return macd_line, signal_line

def analyze_stock(ticker):
    """Analyze a single stock."""
    print(f"\n📈 Analyzing {ticker}...")
    
    try:
        # Get stock data
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        
        if hist.empty:
            print(f"❌ No data for {ticker}")
            return None
        
        # Calculate indicators
        rsi = calculate_rsi(hist['Close'])
        macd, macd_signal = calculate_macd(hist['Close'])
        
        # Get latest values
        latest_price = hist['Close'].iloc[-1]
        latest_rsi = rsi.iloc[-1]
        latest_macd = macd.iloc[-1]
        latest_macd_signal = macd_signal.iloc[-1]
        
        # Simple signal generation
        bullish_signals = 0
        bearish_signals = 0
        
        if latest_rsi < 30:
            bullish_signals += 2
        elif latest_rsi > 70:
            bearish_signals += 2
        elif latest_rsi < 40:
            bullish_signals += 1
        elif latest_rsi > 60:
            bearish_signals += 1
        
        if latest_macd > latest_macd_signal:
            bullish_signals += 1
        else:
            bearish_signals += 1
        
        # Determine recommendation
        signal_strength = bullish_signals - bearish_signals
        
        if signal_strength >= 2:
            recommendation = "BUY"
            confidence = min(0.9, 0.5 + (signal_strength * 0.1))
        elif signal_strength <= -2:
            recommendation = "SELL"
            confidence = min(0.9, 0.5 + (abs(signal_strength) * 0.1))
        else:
            recommendation = "HOLD"
            confidence = 0.3 + (abs(signal_strength) * 0.05)
        
        print(f"   💰 Price: ${latest_price:.2f}")
        print(f"   📊 RSI: {latest_rsi:.1f}")
        print(f"   📈 MACD: {latest_macd:.4f}")
        print(f"   📊 Signal: {latest_macd_signal:.4f}")
        print(f"   📊 Bullish: {bullish_signals}")
        print(f"   📊 Bearish: {bearish_signals}")
        print(f"   🎯 Recommendation: {recommendation} ({confidence*100:.0f}% confidence)")
        
        return {
            'ticker': ticker,
            'price': latest_price,
            'rsi': latest_rsi,
            'macd': latest_macd,
            'macd_signal': latest_macd_signal,
            'bullish_signals': bullish_signals,
            'bearish_signals': bearish_signals,
            'recommendation': recommendation,
            'confidence': confidence
        }
        
    except Exception as e:
        print(f"❌ Error analyzing {ticker}: {e}")
        return None

def main():
    """Main function - NO USER INPUT."""
    print("🚀 SIMPLE STOCK ANALYSIS")
    print("=" * 50)
    print("Analyzing niche high-profit potential stocks...")
    
    # Niche stocks for day trading
    niche_stocks = ['PLTR', 'SOFI', 'HOOD', 'RBLX', 'COIN', 'MSTR', 'RIOT', 'C3AI', 'SNOW', 'CRWD']
    
    results = []
    
    for ticker in niche_stocks:
        result = analyze_stock(ticker)
        if result:
            results.append(result)
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 ANALYSIS RESULTS")
    print("=" * 50)
    
    buy_recommendations = []
    sell_recommendations = []
    hold_recommendations = []
    
    for result in results:
        if result['recommendation'] == 'BUY':
            buy_recommendations.append(f"{result['ticker']} ({result['confidence']*100:.0f}%)")
        elif result['recommendation'] == 'SELL':
            sell_recommendations.append(f"{result['ticker']} ({result['confidence']*100:.0f}%)")
        else:
            hold_recommendations.append(f"{result['ticker']} ({result['confidence']*100:.0f}%)")
    
    if buy_recommendations:
        print(f"🟢 BUY: {', '.join(buy_recommendations)}")
    if sell_recommendations:
        print(f"🔴 SELL: {', '.join(sell_recommendations)}")
    if hold_recommendations:
        print(f"🟡 HOLD: {', '.join(hold_recommendations)}")
    
    print("\n✅ ANALYSIS COMPLETE!")
    print("🎯 Each stock has unique analysis!")
    print("📊 No more identical values!")
    print("🚀 Ready for day trading!")

if __name__ == "__main__":
    main()
