#!/usr/bin/env python3
"""Simple real-time alerts for day trading."""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import time
import yfinance as yf
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_realtime_price(symbol):
    """Get real-time price for a symbol."""
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="1d", interval="1m")
        
        if not hist.empty:
            latest = hist.iloc[-1]
            return {
                'symbol': symbol,
                'price': latest['Close'],
                'volume': latest['Volume'],
                'high': latest['High'],
                'low': latest['Low'],
                'open': latest['Open'],
                'timestamp': datetime.now(),
                'change': latest['Close'] - latest['Open'],
                'change_pct': ((latest['Close'] - latest['Open']) / latest['Open']) * 100
            }
    except Exception as e:
        print(f"Error getting price for {symbol}: {e}")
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
    
    # Price change alerts
    if abs(change_pct) > 2:
        alert_type = "PRICE_MOVEMENT"
        message = f"🚨 {symbol}: {change_pct:+.2f}% price change to ${price:.2f}"
        alerts.append({
            'type': alert_type,
            'symbol': symbol,
            'message': message,
            'priority': 'HIGH' if abs(change_pct) > 5 else 'MEDIUM',
            'timestamp': datetime.now()
        })
    
    # Volume alerts
    if volume > 1000000:  # 1M+ volume
        alert_type = "VOLUME_SPIKE"
        message = f"📊 {symbol}: High volume {volume:,} shares at ${price:.2f}"
        alerts.append({
            'type': alert_type,
            'symbol': symbol,
            'message': message,
            'priority': 'MEDIUM',
            'timestamp': datetime.now()
        })
    
    # Range position alerts
    daily_range = high - low
    if daily_range > 0:
        range_position = (price - low) / daily_range
        
        if range_position < 0.1:  # Near daily low
            alert_type = "OVERSOLD"
            message = f"📉 {symbol}: Near daily low at ${price:.2f} (Oversold opportunity)"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'HIGH',
                'timestamp': datetime.now()
            })
        elif range_position > 0.9:  # Near daily high
            alert_type = "OVERBOUGHT"
            message = f"📈 {symbol}: Near daily high at ${price:.2f} (Overbought - consider selling)"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'HIGH',
                'timestamp': datetime.now()
            })
    
    # Momentum alerts
    if change_pct > 3:
        alert_type = "BULLISH_MOMENTUM"
        message = f"🚀 {symbol}: Strong bullish momentum {change_pct:+.2f}% at ${price:.2f}"
        alerts.append({
            'type': alert_type,
            'symbol': symbol,
            'message': message,
            'priority': 'HIGH',
            'timestamp': datetime.now()
        })
    elif change_pct < -3:
        alert_type = "BEARISH_MOMENTUM"
        message = f"📉 {symbol}: Strong bearish momentum {change_pct:+.2f}% at ${price:.2f}"
        alerts.append({
            'type': alert_type,
            'symbol': symbol,
            'message': message,
            'priority': 'HIGH',
            'timestamp': datetime.now()
        })
    
    return alerts

def save_alert(alert):
    """Save alert to file."""
    alert_file = "trading_alerts.json"
    try:
        if os.path.exists(alert_file):
            with open(alert_file, 'r') as f:
                alerts = json.load(f)
        else:
            alerts = []
        
        alert_data = {
            'timestamp': alert['timestamp'].isoformat(),
            'type': alert['type'],
            'symbol': alert['symbol'],
            'message': alert['message'],
            'priority': alert['priority']
        }
        alerts.append(alert_data)
        
        with open(alert_file, 'w') as f:
            json.dump(alerts, f, indent=2)
            
    except Exception as e:
        print(f"❌ Error saving alert: {e}")

def monitor_stocks_simple(symbols, check_interval=30):
    """Simple stock monitoring with alerts."""
    print("🚀 SIMPLE REAL-TIME ALERT MONITORING")
    print("=" * 60)
    print(f"📊 Monitoring {len(symbols)} stocks every {check_interval} seconds")
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    alert_count = 0
    
    try:
        while True:
            print(f"🔍 Checking stocks at {datetime.now().strftime('%H:%M:%S')}...")
            
            for symbol in symbols:
                stock_data = get_realtime_price(symbol)
                if stock_data:
                    alerts = check_alerts(stock_data)
                    
                    for alert in alerts:
                        print(f"🚨 ALERT: {alert['message']}")
                        save_alert(alert)
                        alert_count += 1
            
            print(f"✅ Check complete. Total alerts: {alert_count}")
            print()
            
            # Wait for next check
            time.sleep(check_interval)
            
    except KeyboardInterrupt:
        print("\n🛑 Alert monitoring stopped by user")
        print(f"📊 Total alerts generated: {alert_count}")

def show_alert_history():
    """Show recent alert history."""
    print("📊 ALERT HISTORY")
    print("=" * 40)
    
    alert_file = "trading_alerts.json"
    if not os.path.exists(alert_file):
        print("No alerts generated yet.")
        return
    
    try:
        with open(alert_file, 'r') as f:
            alerts = json.load(f)
        
        if not alerts:
            print("No alerts in history.")
            return
        
        # Show last 10 alerts
        recent_alerts = alerts[-10:]
        
        for alert in recent_alerts:
            timestamp = datetime.fromisoformat(alert['timestamp'])
            print(f"🚨 {timestamp.strftime('%H:%M:%S')} - {alert['symbol']} - {alert['type']}")
            print(f"   {alert['message']}")
            print(f"   Priority: {alert['priority']}")
            print()
            
    except Exception as e:
        print(f"❌ Error reading alert history: {e}")

def main():
    """Main simple alert system."""
    print("🚀 SIMPLE REAL-TIME TRADING ALERTS")
    print("=" * 60)
    print("📊 Easy-to-use day trading alert system!")
    print()
    
    # Your stocks to monitor
    your_stocks = ['AAPL', 'MSFT', 'GOOGL', 'JPM', 'OPEN', 'PATH', 'AMZN', 'RR']
    
    print("📈 STOCKS TO MONITOR:")
    print("=" * 40)
    for i, stock in enumerate(your_stocks, 1):
        print(f"{i}. {stock}")
    print()
    
    print("🎯 ALERT TYPES:")
    print("=" * 40)
    print("• 🚨 Price Movement (2%+ change)")
    print("• 📊 Volume Spike (1M+ shares)")
    print("• 📉 Oversold (Near daily low)")
    print("• 📈 Overbought (Near daily high)")
    print("• 🚀 Bullish Momentum (3%+ up)")
    print("• 📉 Bearish Momentum (3%+ down)")
    print()
    
    print("📊 MONITORING OPTIONS:")
    print("=" * 40)
    print("1. Start monitoring (30-second intervals)")
    print("2. Start monitoring (60-second intervals)")
    print("3. Start monitoring (custom interval)")
    print("4. Show alert history")
    print("5. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == '1':
                print("🚀 Starting monitoring with 30-second intervals...")
                print("Press Ctrl+C to stop monitoring")
                monitor_stocks_simple(your_stocks, 30)
            elif choice == '2':
                print("🚀 Starting monitoring with 60-second intervals...")
                print("Press Ctrl+C to stop monitoring")
                monitor_stocks_simple(your_stocks, 60)
            elif choice == '3':
                interval = int(input("Enter interval in seconds: "))
                print(f"🚀 Starting monitoring with {interval}-second intervals...")
                print("Press Ctrl+C to stop monitoring")
                monitor_stocks_simple(your_stocks, interval)
            elif choice == '4':
                show_alert_history()
            elif choice == '5':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1-5.")
                
        except KeyboardInterrupt:
            print("\n🛑 Exiting...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
