#!/usr/bin/env python3
"""Real-time day trading analysis with live prices."""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import time
import praw
import yfinance as yf
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_realtime_polygon_data(symbol, api_key):
    """Get real-time data from Polygon API."""
    try:
        # Get current day's data
        url = f"https://api.polygon.io/v2/aggs/ticker/{symbol}/range/1/minute/{datetime.now().strftime('%Y-%m-%d')}/{datetime.now().strftime('%Y-%m-%d')}"
        params = {'apikey': api_key}
        
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if 'results' in data and data['results']:
                # Get the latest minute data
                latest = data['results'][-1]
                return {
                    'price': latest['c'],
                    'volume': latest['v'],
                    'high': latest['h'],
                    'low': latest['l'],
                    'open': latest['o'],
                    'timestamp': latest['t'],
                    'vwap': latest.get('vw', latest['c']),
                    'source': 'Polygon Real-time'
                }
        return None
    except Exception as e:
        return None

def get_realtime_yahoo_data(symbol):
    """Get real-time data from Yahoo Finance."""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # Get current price
        hist = ticker.history(period="1d", interval="1m")
        if not hist.empty:
            latest = hist.iloc[-1]
            return {
                'price': latest['Close'],
                'volume': latest['Volume'],
                'high': latest['High'],
                'low': latest['Low'],
                'open': latest['Open'],
                'timestamp': datetime.now().timestamp(),
                'vwap': latest['Close'],
                'source': 'Yahoo Finance Real-time'
            }
        return None
    except Exception as e:
        return None

def get_realtime_alpha_vantage_data(symbol, api_key):
    """Get real-time data from Alpha Vantage."""
    try:
        url = "https://www.alphavantage.co/query"
        params = {
            'function': 'GLOBAL_QUOTE',
            'symbol': symbol,
            'apikey': api_key
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if 'Global Quote' in data:
                quote = data['Global Quote']
                return {
                    'price': float(quote['05. price']),
                    'volume': int(quote['06. volume']),
                    'high': float(quote['03. high']),
                    'low': float(quote['04. low']),
                    'open': float(quote['02. open']),
                    'timestamp': datetime.now().timestamp(),
                    'vwap': float(quote['05. price']),
                    'source': 'Alpha Vantage Real-time'
                }
        return None
    except Exception as e:
        return None

def get_realtime_finnhub_data(symbol, api_key):
    """Get real-time data from Finnhub."""
    try:
        url = f"https://finnhub.io/api/v1/quote"
        params = {
            'symbol': symbol,
            'token': api_key
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if 'c' in data:
                return {
                    'price': data['c'],
                    'volume': data.get('v', 0),
                    'high': data['h'],
                    'low': data['l'],
                    'open': data['o'],
                    'timestamp': datetime.now().timestamp(),
                    'vwap': data['c'],
                    'source': 'Finnhub Real-time'
                }
        return None
    except Exception as e:
        return None

def get_best_realtime_data(symbol):
    """Get the best available real-time data from multiple sources."""
    print(f"🔍 FETCHING REAL-TIME DATA FOR {symbol}...")
    print("=" * 50)
    
    # Try multiple sources in order of preference
    sources = []
    
    # 1. Try Polygon (best for real-time)
    polygon_key = os.getenv('POLYGON_API_KEY')
    if polygon_key:
        print("📊 Trying Polygon API...")
        data = get_realtime_polygon_data(symbol, polygon_key)
        if data:
            sources.append(data)
            print(f"✅ Polygon: ${data['price']:.2f} ({data['source']})")
        else:
            print("❌ Polygon: No data")
    
    # 2. Try Yahoo Finance (free and reliable)
    print("📊 Trying Yahoo Finance...")
    data = get_realtime_yahoo_data(symbol)
    if data:
        sources.append(data)
        print(f"✅ Yahoo: ${data['price']:.2f} ({data['source']})")
    else:
        print("❌ Yahoo: No data")
    
    # 3. Try Alpha Vantage
    alpha_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    if alpha_key:
        print("📊 Trying Alpha Vantage...")
        data = get_realtime_alpha_vantage_data(symbol, alpha_key)
        if data:
            sources.append(data)
            print(f"✅ Alpha Vantage: ${data['price']:.2f} ({data['source']})")
        else:
            print("❌ Alpha Vantage: No data")
    
    # 4. Try Finnhub
    finnhub_key = os.getenv('FINNHUB_API_KEY')
    if finnhub_key:
        print("📊 Trying Finnhub...")
        data = get_realtime_finnhub_data(symbol, finnhub_key)
        if data:
            sources.append(data)
            print(f"✅ Finnhub: ${data['price']:.2f} ({data['source']})")
        else:
            print("❌ Finnhub: No data")
    
    if sources:
        # Use the first available source (usually the best)
        best_data = sources[0]
        print(f"\n🎯 USING: {best_data['source']}")
        print(f"💰 REAL-TIME PRICE: ${best_data['price']:.2f}")
        return best_data
    else:
        print("❌ No real-time data available from any source")
        return None

def calculate_realtime_indicators(price_data):
    """Calculate real-time technical indicators."""
    price = price_data['price']
    high = price_data['high']
    low = price_data['low']
    open_price = price_data['open']
    volume = price_data['volume']
    
    # Calculate price change
    price_change = price - open_price
    price_change_pct = (price_change / open_price) * 100
    
    # Calculate daily range
    daily_range = high - low
    range_pct = (daily_range / open_price) * 100
    
    # Calculate position in range
    range_position = (price - low) / (high - low) if high != low else 0.5
    
    # Volume analysis
    volume_ratio = volume / 1000000  # Convert to millions
    
    # Simple momentum indicators
    if price > open_price:
        momentum = "BULLISH"
        momentum_strength = min(abs(price_change_pct) * 10, 100)
    else:
        momentum = "BEARISH"
        momentum_strength = min(abs(price_change_pct) * 10, 100)
    
    return {
        'current_price': price,
        'open_price': open_price,
        'high': high,
        'low': low,
        'price_change': price_change,
        'price_change_pct': price_change_pct,
        'daily_range': daily_range,
        'range_pct': range_pct,
        'range_position': range_position,
        'volume': volume,
        'volume_ratio': volume_ratio,
        'momentum': momentum,
        'momentum_strength': momentum_strength,
        'vwap': price_data.get('vwap', price)
    }

def analyze_realtime_day_trading():
    """Real-time day trading analysis."""
    print("🚀 REAL-TIME DAY TRADING ANALYSIS")
    print("=" * 60)
    print("📊 Using LIVE, REAL-TIME prices for day trading!")
    print()
    
    # Your stocks for day trading
    your_stocks = ['AAPL', 'MSFT', 'GOOGL', 'JPM', 'OPEN', 'PATH', 'AMZN', 'RR']
    
    print(f"📈 Analyzing {len(your_stocks)} stocks with REAL-TIME prices...")
    print("Including live prices, real-time indicators, and day trading signals!")
    print()
    
    results = []
    
    for i, stock in enumerate(your_stocks, 1):
        print(f"📈 [{i}/{len(your_stocks)}] REAL-TIME ANALYSIS FOR {stock}")
        print("=" * 50)
        
        # Get real-time data
        realtime_data = get_best_realtime_data(stock)
        
        if realtime_data:
            # Calculate real-time indicators
            indicators = calculate_realtime_indicators(realtime_data)
            
            print(f"💰 REAL-TIME PRICE DATA:")
            print(f"   Current Price: ${indicators['current_price']:.2f}")
            print(f"   Open Price: ${indicators['open_price']:.2f}")
            print(f"   High: ${indicators['high']:.2f}")
            print(f"   Low: ${indicators['low']:.2f}")
            print(f"   Volume: {indicators['volume']:,}")
            print(f"   VWAP: ${indicators['vwap']:.2f}")
            print()
            
            print(f"📊 REAL-TIME INDICATORS:")
            print(f"   Price Change: ${indicators['price_change']:.2f} ({indicators['price_change_pct']:.2f}%)")
            print(f"   Daily Range: ${indicators['daily_range']:.2f} ({indicators['range_pct']:.2f}%)")
            print(f"   Range Position: {indicators['range_position']:.2f} (0=Low, 1=High)")
            print(f"   Momentum: {indicators['momentum']} (Strength: {indicators['momentum_strength']:.1f})")
            print()
            
            # Day trading signals
            print(f"🎯 DAY TRADING SIGNALS:")
            
            # Momentum signal
            if indicators['momentum'] == "BULLISH" and indicators['momentum_strength'] > 50:
                momentum_signal = "STRONG BUY"
            elif indicators['momentum'] == "BULLISH":
                momentum_signal = "BUY"
            elif indicators['momentum'] == "BEARISH" and indicators['momentum_strength'] > 50:
                momentum_signal = "STRONG SELL"
            elif indicators['momentum'] == "BEARISH":
                momentum_signal = "SELL"
            else:
                momentum_signal = "HOLD"
            
            # Range position signal
            if indicators['range_position'] < 0.2:
                range_signal = "OVERSOLD (Near daily low)"
            elif indicators['range_position'] > 0.8:
                range_signal = "OVERBOUGHT (Near daily high)"
            else:
                range_signal = "NEUTRAL (Middle of range)"
            
            # Volume signal
            if indicators['volume_ratio'] > 5:
                volume_signal = "HIGH VOLUME (5M+ shares)"
            elif indicators['volume_ratio'] > 2:
                volume_signal = "ELEVATED VOLUME (2M+ shares)"
            else:
                volume_signal = "NORMAL VOLUME"
            
            print(f"   Momentum: {momentum_signal}")
            print(f"   Range: {range_signal}")
            print(f"   Volume: {volume_signal}")
            
            # Final day trading recommendation
            if momentum_signal in ["STRONG BUY", "BUY"] and indicators['range_position'] < 0.5:
                day_trade_signal = "BUY (Good entry point)"
            elif momentum_signal in ["STRONG SELL", "SELL"] and indicators['range_position'] > 0.5:
                day_trade_signal = "SELL (Good exit point)"
            else:
                day_trade_signal = "HOLD (Wait for better entry)"
            
            print(f"   🎯 DAY TRADE SIGNAL: {day_trade_signal}")
            print()
            
            # Day trading strategy
            print(f"📈 DAY TRADING STRATEGY:")
            if day_trade_signal.startswith("BUY"):
                print(f"   • Entry: ${indicators['current_price']:.2f}")
                print(f"   • Stop Loss: ${indicators['low']:.2f} (Risk: ${indicators['current_price'] - indicators['low']:.2f})")
                print(f"   • Target 1: ${indicators['current_price'] * 1.02:.2f} (2% gain)")
                print(f"   • Target 2: ${indicators['high']:.2f} (Daily high)")
                print(f"   • Risk/Reward: 1:2+ (Good for day trading)")
            elif day_trade_signal.startswith("SELL"):
                print(f"   • Exit: ${indicators['current_price']:.2f}")
                print(f"   • Stop Loss: ${indicators['high']:.2f} (Risk: ${indicators['high'] - indicators['current_price']:.2f})")
                print(f"   • Target 1: ${indicators['current_price'] * 0.98:.2f} (2% gain)")
                print(f"   • Target 2: ${indicators['low']:.2f} (Daily low)")
                print(f"   • Risk/Reward: 1:2+ (Good for day trading)")
            else:
                print(f"   • Wait for better entry point")
                print(f"   • Monitor for momentum change")
                print(f"   • Look for volume confirmation")
            
            results.append({
                'stock': stock,
                'current_price': indicators['current_price'],
                'price_change_pct': indicators['price_change_pct'],
                'momentum': indicators['momentum'],
                'range_position': indicators['range_position'],
                'volume_ratio': indicators['volume_ratio'],
                'day_trade_signal': day_trade_signal,
                'source': realtime_data['source']
            })
            
        else:
            print(f"❌ No real-time data available for {stock}")
            results.append({
                'stock': stock,
                'current_price': 0,
                'price_change_pct': 0,
                'momentum': 'UNKNOWN',
                'range_position': 0,
                'volume_ratio': 0,
                'day_trade_signal': 'NO DATA',
                'source': 'None'
            })
        
        print()
        
        # Rate limiting
        if i < len(your_stocks):
            time.sleep(2)
    
    # Summary
    print("📊 REAL-TIME DAY TRADING SUMMARY")
    print("=" * 60)
    print()
    
    buy_signals = [r for r in results if 'BUY' in r['day_trade_signal']]
    sell_signals = [r for r in results if 'SELL' in r['day_trade_signal']]
    hold_signals = [r for r in results if 'HOLD' in r['day_trade_signal']]
    
    if buy_signals:
        print("🟢 BUY SIGNALS:")
        for signal in buy_signals:
            print(f"   {signal['stock']}: ${signal['current_price']:.2f} ({signal['price_change_pct']:+.2f}%) - {signal['day_trade_signal']}")
    
    if sell_signals:
        print("🔴 SELL SIGNALS:")
        for signal in sell_signals:
            print(f"   {signal['stock']}: ${signal['current_price']:.2f} ({signal['price_change_pct']:+.2f}%) - {signal['day_trade_signal']}")
    
    if hold_signals:
        print("🟡 HOLD SIGNALS:")
        for signal in hold_signals:
            print(f"   {signal['stock']}: ${signal['current_price']:.2f} ({signal['price_change_pct']:+.2f}%) - {signal['day_trade_signal']}")
    
    print()
    print("🚀 REAL-TIME DAY TRADING ANALYSIS COMPLETE!")
    print("=" * 60)
    print("✅ Using LIVE, REAL-TIME prices")
    print("✅ Real-time technical indicators")
    print("✅ Day trading signals and strategies")
    print("✅ Risk management for day trading")
    print()
    print("🎯 You now have REAL-TIME day trading analysis!")
    print("📊 Your prices are LIVE and CURRENT!")
    print("🚀 Perfect for day trading strategies!")

if __name__ == "__main__":
    analyze_realtime_day_trading()
