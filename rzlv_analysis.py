#!/usr/bin/env python3
"""RZLV analysis for put option strategy."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np

def analyze_rzlv():
    """Analyze RZLV for put option strategy."""
    print('📊 RZLV ANALYSIS - Current Price & Put Strategy')
    print('=' * 50)
    print()
    
    try:
        # Get RZLV data
        price_ingester = PriceDataIngester()
        rzlv_data = price_ingester.get_yahoo_data('RZLV', '2024-01-01', '2024-12-31')
        
        if rzlv_data.empty or len(rzlv_data) < 20:
            print('❌ RZLV data not available or insufficient data')
            return
        
        # Technical analysis
        prices = rzlv_data['close']
        rsi_val = rsi(prices, window=14).iloc[-1]
        macd_line, signal_line, histogram = macd(prices)
        macd_val = macd_line.iloc[-1]
        current_price = prices.iloc[-1]
        
        # Calculate additional metrics
        volatility = prices.rolling(20).std().iloc[-1] / current_price * 100
        price_change_1d = ((prices.iloc[-1] - prices.iloc[-2]) / prices.iloc[-2]) * 100
        price_change_5d = ((prices.iloc[-1] - prices.iloc[-6]) / prices.iloc[-6]) * 100
        
        print('📊 RZLV CURRENT ANALYSIS:')
        print('-' * 30)
        print(f'Current Price: ${current_price:.2f}')
        print(f'RSI: {rsi_val:.1f} ({"Oversold" if rsi_val < 30 else "Overbought" if rsi_val > 70 else "Normal"})')
        print(f'MACD: {macd_val:.2f} ({"Positive" if macd_val > 0 else "Negative"} momentum)')
        print(f'Volatility: {volatility:.1f}%')
        print(f'1-Day Change: {price_change_1d:+.2f}%')
        print(f'5-Day Change: {price_change_5d:+.2f}%')
        print()
        
        # Put strategy analysis
        print('📉 RZLV PUT OPTION ANALYSIS:')
        print('-' * 35)
        
        if rsi_val > 70 and macd_val < 0:
            print('🟢 STRONG PUT SIGNAL:')
            print('• RSI overbought (>70)')
            print('• MACD negative momentum')
            print('• High probability of decline')
            print('• Recommended strike: ${:.2f} (2% OTM)'.format(current_price * 0.98))
            print('• Expiration: 1-2 weeks')
            print('• Risk: MODERATE')
        elif rsi_val > 50 and macd_val < 0:
            print('🟡 MODERATE PUT SIGNAL:')
            print('• RSI in upper range')
            print('• MACD negative momentum')
            print('• Moderate probability of decline')
            print('• Recommended strike: ${:.2f} (2% OTM)'.format(current_price * 0.98))
            print('• Expiration: 1-2 weeks')
            print('• Risk: MODERATE')
        else:
            print('🔴 WEAK PUT SIGNAL:')
            print('• RSI not overbought')
            print('• MACD not clearly negative')
            print('• Low probability of decline')
            print('• Consider waiting for better entry')
            print('• Risk: HIGH')
        
        print()
        print('💡 RZLV PUT STRATEGY RECOMMENDATIONS:')
        print('-' * 45)
        print('• Strike Price: ${:.2f} (2% OTM)'.format(current_price * 0.98))
        print('• Expiration: 1-2 weeks')
        print('• Entry: Wait for RSI > 70 for better signal')
        print('• Exit: Take profits at 20-30% gain')
        print('• Stop Loss: Exit if RSI drops below 50')
        print()
        
        # RZLV specific information
        print('🏢 RZLV ETF INFORMATION:')
        print('-' * 30)
        print('• Name: Invesco S&P 500 Low Volatility ETF')
        print('• Type: Leveraged ETF (2x)')
        print('• Sector: Low volatility stocks')
        print('• Risk Level: HIGH (leveraged)')
        print('• Volatility: High due to leverage')
        print()
        
        print('⚠️ RZLV RISK WARNINGS:')
        print('-' * 30)
        print('• RZLV is a LEVERAGED ETF (2x exposure)')
        print('• Can move quickly in either direction')
        print('• High volatility due to leverage')
        print('• Use SMALL position sizes')
        print('• Monitor closely - can lose value fast')
        print('• Not suitable for beginners')
        print()
        
        # Put option strategy details
        print('📉 PUT OPTION STRATEGY FOR RZLV:')
        print('-' * 40)
        print()
        print('🎯 ENTRY CONDITIONS:')
        print('• Wait for RSI > 70 (overbought)')
        print('• MACD turning negative')
        print('• Price near resistance levels')
        print('• Market showing weakness')
        print()
        print('💰 POSITION SIZING:')
        print('• Use SMALL amounts only')
        print('• Risk only 1-2% of account')
        print('• RZLV is high risk')
        print('• Consider it a speculative play')
        print()
        print('⏰ TIMING:')
        print('• Enter early in the week')
        print('• Avoid earnings periods')
        print('• Watch for market direction')
        print('• Exit before expiration')
        print()
        print('🎯 PROFIT TARGETS:')
        print('• Take profits at 20-30% gain')
        print('• Don\'t get greedy')
        print('• RZLV can reverse quickly')
        print('• Use trailing stops')
        print()
        
    except Exception as e:
        print(f'Error analyzing RZLV: {e}')

if __name__ == "__main__":
    analyze_rzlv()
