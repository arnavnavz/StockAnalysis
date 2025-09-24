#!/usr/bin/env python3
"""Quick and simple real-time alerts for day trading."""

import yfinance as yf
import time
import json
from datetime import datetime

def get_stock_price(symbol):
    """Get current stock price."""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        hist = ticker.history(period="1d", interval="1m")
        
        if not hist.empty:
            latest = hist.iloc[-1]
            return {
                'symbol': symbol,
                'price': latest['Close'],
                'volume': latest['Volume'],
                'change': latest['Close'] - latest['Open'],
                'change_pct': ((latest['Close'] - latest['Open']) / latest['Open']) * 100,
                'high': latest['High'],
                'low': latest['Low']
            }
    except Exception as e:
        print(f"Error getting {symbol}: {e}")
        return None

def check_alerts(stock_data):
    """Check for trading alerts."""
    alerts = []
    symbol = stock_data['symbol']
    price = stock_data['price']
    change_pct = stock_data['change_pct']
    volume = stock_data['volume']
    high = stock_data['high']
    low = stock_data['low']
    
    # Price movement alerts
    if abs(change_pct) > 2:
        alert = f"🚨 {symbol}: {change_pct:+.2f}% change to ${price:.2f}"
        alerts.append(alert)
    
    # Volume alerts
    if volume > 1000000:
        alert = f"📊 {symbol}: High volume {volume:,} shares"
        alerts.append(alert)
    
    # Range position alerts
    daily_range = high - low
    if daily_range > 0:
        range_position = (price - low) / daily_range
        
        if range_position < 0.1:
            alert = f"📉 {symbol}: Near daily low at ${price:.2f} (Oversold!)"
            alerts.append(alert)
        elif range_position > 0.9:
            alert = f"📈 {symbol}: Near daily high at ${price:.2f} (Overbought!)"
            alerts.append(alert)
    
    # Momentum alerts
    if change_pct > 3:
        alert = f"🚀 {symbol}: Strong bullish momentum {change_pct:+.2f}%"
        alerts.append(alert)
    elif change_pct < -3:
        alert = f"📉 {symbol}: Strong bearish momentum {change_pct:+.2f}%"
        alerts.append(alert)
    
    return alerts

def monitor_stocks():
    """Monitor stocks and show alerts."""
    print("🚀 REAL-TIME STOCK ALERTS")
    print("=" * 50)
    print("Monitoring your stocks for trading opportunities...")
    print("Press Ctrl+C to stop")
    print()
    
    # Your stocks to monitor
    stocks = ['AAPL', 'MSFT', 'GOOGL', 'JPM', 'OPEN', 'PATH', 'AMZN', 'RR']
    
    try:
        while True:
            print(f"🔍 Checking at {datetime.now().strftime('%H:%M:%S')}...")
            
            for stock in stocks:
                stock_data = get_stock_price(stock)
                if stock_data:
                    alerts = check_alerts(stock_data)
                    for alert in alerts:
                        print(f"  {alert}")
            
            print("✅ Check complete\n")
            time.sleep(30)  # Check every 30 seconds
            
    except KeyboardInterrupt:
        print("\n🛑 Monitoring stopped")

if __name__ == "__main__":
    monitor_stocks()
