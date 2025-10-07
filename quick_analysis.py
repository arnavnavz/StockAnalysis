#!/usr/bin/env python3
"""
Quick Stock Analysis - Bypass all issues
========================================
"""

import yfinance as yf
import pandas as pd
import numpy as np

def quick_analysis():
    print("🚀 QUICK STOCK ANALYSIS")
    print("=" * 40)
    
    # Niche stocks for day trading
    stocks = ['PLTR', 'SOFI', 'HOOD', 'RBLX', 'COIN', 'MSTR', 'RIOT', 'C3AI', 'SNOW', 'CRWD']
    
    results = []
    
    for ticker in stocks:
        try:
            print(f"\n📈 {ticker}:")
            
            # Get data
            stock = yf.Ticker(ticker)
            hist = stock.history(period="5d")
            
            if hist.empty:
                print(f"   ❌ No data")
                continue
            
            # Get latest price
            latest_price = hist['Close'].iloc[-1]
            price_change = hist['Close'].pct_change().iloc[-1] * 100
            
            # Simple RSI calculation
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            latest_rsi = rsi.iloc[-1]
            
            # Simple recommendation
            if latest_rsi < 30:
                rec = "BUY"
                conf = "HIGH"
            elif latest_rsi > 70:
                rec = "SELL" 
                conf = "HIGH"
            else:
                rec = "HOLD"
                conf = "MEDIUM"
            
            print(f"   💰 Price: ${latest_price:.2f} ({price_change:+.1f}%)")
            print(f"   📊 RSI: {latest_rsi:.1f}")
            print(f"   🎯 {rec} ({conf} confidence)")
            
            results.append({
                'ticker': ticker,
                'price': latest_price,
                'change': price_change,
                'rsi': latest_rsi,
                'rec': rec,
                'conf': conf
            })
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 SUMMARY")
    print("=" * 40)
    
    buy_stocks = [r for r in results if r['rec'] == 'BUY']
    sell_stocks = [r for r in results if r['rec'] == 'SELL']
    hold_stocks = [r for r in results if r['rec'] == 'HOLD']
    
    if buy_stocks:
        print(f"🟢 BUY: {', '.join([f\"{r['ticker']} (${r['price']:.2f})\" for r in buy_stocks])}")
    if sell_stocks:
        print(f"🔴 SELL: {', '.join([f\"{r['ticker']} (${r['price']:.2f})\" for r in sell_stocks])}")
    if hold_stocks:
        print(f"🟡 HOLD: {', '.join([f\"{r['ticker']} (${r['price']:.2f})\" for r in hold_stocks])}")
    
    print("\n✅ Analysis complete!")

if __name__ == "__main__":
    quick_analysis()
