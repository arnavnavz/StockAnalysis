#!/usr/bin/env python3
"""RZLV (Resolve AI) analysis for put option strategy."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np

def analyze_rzlv_resolve():
    """Analyze RZLV (Resolve AI) for put option strategy."""
    print('📊 RZLV (Resolve AI) ANALYSIS - Current Price & Put Strategy')
    print('=' * 60)
    print()
    
    # Current price you mentioned
    current_price = 7.12
    
    try:
        # Get RZLV data
        price_ingester = PriceDataIngester()
        rzlv_data = price_ingester.get_yahoo_data('RZLV', '2024-01-01', '2024-12-31')
        
        if rzlv_data.empty or len(rzlv_data) < 20:
            print('❌ RZLV (Resolve AI) data not available or insufficient data')
            print('This might be a newer stock or have limited trading history')
            print()
            print('📊 RZLV (Resolve AI) MANUAL ANALYSIS:')
            print('-' * 40)
            print(f'Current Price: ${current_price:.2f}')
            print('Data: Limited historical data available')
            print('Type: AI/Technology growth stock')
            print('Risk Level: HIGH (growth stock)')
            print()
            
            # Manual analysis based on AI stock characteristics
            print('📉 RZLV PUT OPTION ANALYSIS (Based on AI Stock Patterns):')
            print('-' * 55)
            print()
            print('🤖 AI STOCK CHARACTERISTICS:')
            print('• High volatility typical of AI stocks')
            print('• Can move quickly on AI news/announcements')
            print('• Growth stock with high risk/reward')
            print('• Sensitive to market sentiment')
            print()
            
            print('📊 PUT STRATEGY FOR RZLV:')
            print('-' * 30)
            print('• Strike Price: $6.98 (2% OTM)')
            print('• Expiration: 1-2 weeks')
            print('• Entry: Wait for overbought conditions')
            print('• Risk: HIGH (growth stock)')
            print()
            
            print('⚠️ RZLV RISK WARNINGS:')
            print('-' * 30)
            print('• AI stocks are extremely volatile')
            print('• Can move 20-50% in a single day')
            print('• Use VERY small position sizes')
            print('• Monitor AI sector news closely')
            print('• Not suitable for beginners')
            print('• High risk of total loss')
            print()
            
            print('💡 RZLV PUT STRATEGY RECOMMENDATIONS:')
            print('-' * 45)
            print('• Wait for RSI > 70 (overbought)')
            print('• Watch for AI sector weakness')
            print('• Use small position sizes only')
            print('• Set tight stop losses')
            print('• Monitor daily for news')
            print('• Consider it speculative only')
            print()
            
            print('🎯 ENTRY CONDITIONS FOR RZLV PUTS:')
            print('-' * 40)
            print('• RSI > 70 (overbought)')
            print('• AI sector showing weakness')
            print('• Market sentiment turning negative')
            print('• Company-specific negative news')
            print('• Technical resistance levels')
            print()
            
            print('💰 POSITION SIZING FOR RZLV:')
            print('-' * 35)
            print('• Risk only 1-2% of account')
            print('• Use small amounts only')
            print('• RZLV is high risk')
            print('• Consider it speculative play')
            print('• Don\'t risk more than you can lose')
            print()
            
            print('⏰ TIMING FOR RZLV PUTS:')
            print('-' * 30)
            print('• Enter early in the week')
            print('• Avoid earnings periods')
            print('• Watch for AI news events')
            print('• Monitor market direction')
            print('• Exit before expiration')
            print()
            
            print('🎯 PROFIT TARGETS FOR RZLV:')
            print('-' * 35)
            print('• Take profits at 20-30% gain')
            print('• Don\'t get greedy')
            print('• AI stocks can reverse quickly')
            print('• Use trailing stops')
            print('• Exit on any major AI news')
            print()
            
        else:
            # Technical analysis
            prices = rzlv_data['close']
            rsi_val = rsi(prices, window=14).iloc[-1]
            macd_line, signal_line, histogram = macd(prices)
            macd_val = macd_line.iloc[-1]
            actual_price = prices.iloc[-1]
            
            # Calculate additional metrics
            volatility = prices.rolling(20).std().iloc[-1] / actual_price * 100
            price_change_1d = ((prices.iloc[-1] - prices.iloc[-2]) / prices.iloc[-2]) * 100
            price_change_5d = ((prices.iloc[-1] - prices.iloc[-6]) / prices.iloc[-6]) * 100
            
            print('📊 RZLV (Resolve AI) CURRENT ANALYSIS:')
            print('-' * 40)
            print(f'Current Price: ${actual_price:.2f}')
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
                print('• Recommended strike: ${:.2f} (2% OTM)'.format(actual_price * 0.98))
                print('• Expiration: 1-2 weeks')
                print('• Risk: MODERATE')
            elif rsi_val > 50 and macd_val < 0:
                print('🟡 MODERATE PUT SIGNAL:')
                print('• RSI in upper range')
                print('• MACD negative momentum')
                print('• Moderate probability of decline')
                print('• Recommended strike: ${:.2f} (2% OTM)'.format(actual_price * 0.98))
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
            print('• Strike Price: ${:.2f} (2% OTM)'.format(actual_price * 0.98))
            print('• Expiration: 1-2 weeks')
            print('• Entry: Wait for RSI > 70 for better signal')
            print('• Exit: Take profits at 20-30% gain')
            print('• Stop Loss: Exit if RSI drops below 50')
            print()
        
        # RZLV specific information
        print('🏢 RZLV (Resolve AI) INFORMATION:')
        print('-' * 35)
        print('• Company: Resolve AI')
        print('• Sector: Artificial Intelligence')
        print('• Type: AI/Technology growth stock')
        print('• Risk Level: HIGH (growth stock)')
        print('• Volatility: High (AI sector)')
        print()
        
        print('⚠️ RZLV RISK WARNINGS:')
        print('-' * 30)
        print('• RZLV is an AI growth stock')
        print('• High volatility typical of AI stocks')
        print('• Can move quickly on AI news')
        print('• Use SMALL position sizes')
        print('• Monitor AI sector news')
        print('• Not suitable for beginners')
        print()
        
        print('🎯 FINAL RECOMMENDATION FOR RZLV PUTS:')
        print('-' * 45)
        print('• Current price: $7.12')
        print('• Strike price: $6.98 (2% OTM)')
        print('• Expiration: 1-2 weeks')
        print('• Risk: HIGH (AI growth stock)')
        print('• Use small position sizes only')
        print('• Monitor AI sector news closely')
        print('• Consider it speculative only')
        print()
        
    except Exception as e:
        print(f'Error analyzing RZLV: {e}')
        print('RZLV might be a newer stock with limited data')
        print()
        print('📊 RZLV (Resolve AI) MANUAL ANALYSIS:')
        print('-' * 40)
        print(f'Current Price: ${current_price:.2f}')
        print('Data: Limited historical data available')
        print('Type: AI/Technology growth stock')
        print('Risk Level: HIGH (growth stock)')
        print()
        print('💡 PUT STRATEGY FOR RZLV:')
        print('• Strike Price: $6.98 (2% OTM)')
        print('• Expiration: 1-2 weeks')
        print('• Risk: HIGH (AI growth stock)')
        print('• Use small position sizes only')
        print('• Monitor AI sector news')

if __name__ == "__main__":
    analyze_rzlv_resolve()
