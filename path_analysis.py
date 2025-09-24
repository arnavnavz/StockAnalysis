#!/usr/bin/env python3
"""Detailed analysis of PATH stock for trading opportunities."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def analyze_path_stock():
    """Detailed analysis of PATH stock."""
    print('🎯 PATH STOCK ANALYSIS - Detailed Trading Opportunities')
    print('=' * 60)
    print()
    
    try:
        # Get PATH data
        price_ingester = PriceDataIngester()
        path_data = price_ingester.get_yahoo_data('PATH', '2024-01-01', '2024-12-31')
        
        if path_data.empty or len(path_data) < 20:
            print("❌ PATH data not available or insufficient data")
            return
        
        # Technical analysis
        prices = path_data['close']
        rsi_val = rsi(prices, window=14).iloc[-1]
        macd_line, signal_line, histogram = macd(prices)
        macd_val = macd_line.iloc[-1]
        current_price = prices.iloc[-1]
        
        # Calculate additional metrics
        volatility = prices.rolling(20).std().iloc[-1] / current_price * 100
        price_change_1d = ((prices.iloc[-1] - prices.iloc[-2]) / prices.iloc[-2]) * 100
        price_change_5d = ((prices.iloc[-1] - prices.iloc[-6]) / prices.iloc[-6]) * 100
        
        print('📊 PATH TECHNICAL ANALYSIS:')
        print('-' * 35)
        print(f'Current Price: ${current_price:.2f}')
        print(f'RSI: {rsi_val:.1f} ({"Oversold" if rsi_val < 30 else "Overbought" if rsi_val > 70 else "Normal"})')
        print(f'MACD: {macd_val:.2f} ({"Positive" if macd_val > 0 else "Negative"} momentum)')
        print(f'Volatility: {volatility:.1f}%')
        print(f'1-Day Change: {price_change_1d:+.2f}%')
        print(f'5-Day Change: {price_change_5d:+.2f}%')
        print()
        
        # Generate trading strategies
        strategies = generate_path_strategies(current_price, rsi_val, macd_val, volatility)
        
        print('🎯 PATH TRADING STRATEGIES:')
        print('-' * 35)
        for strategy in strategies:
            print(f"• {strategy['name']}")
            print(f"  Type: {strategy['type']}")
            print(f"  Strike: {strategy['strike']}")
            print(f"  Expiration: {strategy['expiration']}")
            print(f"  Risk Level: {strategy['risk']}")
            print(f"  Reasoning: {strategy['reasoning']}")
            print()
        
        # Options recommendations
        print('📈 PATH OPTIONS RECOMMENDATIONS:')
        print('-' * 40)
        
        if rsi_val < 30 and macd_val > 0:
            print('🟢 BULLISH SIGNAL - Consider CALL OPTIONS')
            print(f'• Strike Price: ${current_price * 1.02:.2f} (2% OTM)')
            print(f'• Expiration: 1-2 weeks')
            print(f'• Reasoning: Oversold with positive momentum')
            print(f'• Risk: MODERATE')
            
        elif rsi_val > 70 and macd_val < 0:
            print('🔴 BEARISH SIGNAL - Consider PUT OPTIONS')
            print(f'• Strike Price: ${current_price * 0.98:.2f} (2% OTM)')
            print(f'• Expiration: 1-2 weeks')
            print(f'• Reasoning: Overbought with negative momentum')
            print(f'• Risk: MODERATE')
            
        else:
            print('⚖️ NEUTRAL SIGNAL - Consider STRADDLE')
            print(f'• Call Strike: ${current_price * 1.02:.2f}')
            print(f'• Put Strike: ${current_price * 0.98:.2f}')
            print(f'• Expiration: 1-2 weeks')
            print(f'• Reasoning: Range bound, high volatility play')
            print(f'• Risk: HIGH')
        
        print()
        
        # PATH-specific insights
        print('🏢 PATH COMPANY INSIGHTS:')
        print('-' * 30)
        print('• Company: UiPath (Robotic Process Automation)')
        print('• Sector: Technology/Software')
        print('• Market Cap: Mid-cap growth stock')
        print('• Volatility: High (typical for growth stocks)')
        print('• WSB Interest: Moderate (tech stock)')
        print()
        
        # Risk assessment
        print('⚠️ PATH RISK ASSESSMENT:')
        print('-' * 30)
        print('• Growth Stock Risk: HIGH')
        print('• Volatility Risk: HIGH')
        print('• Market Cap Risk: MODERATE')
        print('• Sector Risk: MODERATE (tech)')
        print('• Options Risk: HIGH (due to volatility)')
        print()
        
        # Trading recommendations
        print('💡 PATH TRADING RECOMMENDATIONS:')
        print('-' * 40)
        print('• Start SMALL: PATH is volatile')
        print('• Use STOP LOSSES: Protect your capital')
        print('• Watch EARNINGS: Tech stocks move on earnings')
        print('• Consider TIME: Don\'t hold too long')
        print('• Monitor NEWS: RPA sector developments')
        print()
        
    except Exception as e:
        print(f"Error analyzing PATH: {e}")

def generate_path_strategies(price, rsi, macd, volatility):
    """Generate PATH-specific trading strategies."""
    strategies = []
    
    # Strategy 1: Momentum Play
    if macd > 0 and rsi > 50:
        strategies.append({
            'name': 'Momentum Call Play',
            'type': 'CALL OPTIONS',
            'strike': f'${price * 1.02:.2f}',
            'expiration': '1-2 weeks',
            'risk': 'MODERATE',
            'reasoning': 'Positive momentum with RSI in normal range'
        })
    
    # Strategy 2: Oversold Bounce
    if rsi < 30:
        strategies.append({
            'name': 'Oversold Bounce',
            'type': 'CALL OPTIONS',
            'strike': f'${price * 1.01:.2f}',
            'expiration': '1-2 weeks',
            'risk': 'MODERATE',
            'reasoning': 'RSI oversold, potential bounce'
        })
    
    # Strategy 3: Volatility Play
    if volatility > 5:
        strategies.append({
            'name': 'Volatility Straddle',
            'type': 'STRADDLE',
            'strike': f'${price * 0.98:.2f} / ${price * 1.02:.2f}',
            'expiration': '1-2 weeks',
            'risk': 'HIGH',
            'reasoning': 'High volatility, big moves expected'
        })
    
    # Strategy 4: Range Bound
    if 30 <= rsi <= 70 and abs(macd) < 1:
        strategies.append({
            'name': 'Range Bound Play',
            'type': 'STRADDLE',
            'strike': f'${price * 0.99:.2f} / ${price * 1.01:.2f}',
            'expiration': '1-2 weeks',
            'risk': 'MODERATE',
            'reasoning': 'Range bound, small moves expected'
        })
    
    return strategies

if __name__ == "__main__":
    analyze_path_stock()
