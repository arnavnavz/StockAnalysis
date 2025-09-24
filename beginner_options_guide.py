#!/usr/bin/env python3
"""Beginner's guide to options trading and technical analysis."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def beginner_options_guide():
    """Complete beginner's guide to options trading."""
    print('📚 BEGINNER\'S GUIDE TO OPTIONS TRADING')
    print('=' * 50)
    print()
    
    # Explain basic concepts
    explain_basic_concepts()
    print()
    
    # Explain technical indicators
    explain_technical_indicators()
    print()
    
    # Explain options strategies
    explain_options_strategies()
    print()
    
    # Show live examples
    show_live_examples()
    print()
    
    # Risk management
    explain_risk_management()
    print()

def explain_basic_concepts():
    """Explain basic options concepts."""
    print('🎯 BASIC OPTIONS CONCEPTS:')
    print('-' * 30)
    print()
    
    print('📖 WHAT ARE OPTIONS?')
    print('• Options give you the RIGHT (not obligation) to buy/sell stocks')
    print('• CALL OPTIONS: Right to BUY a stock at a specific price')
    print('• PUT OPTIONS: Right to SELL a stock at a specific price')
    print('• You pay a PREMIUM (cost) to buy the option')
    print('• Options have EXPIRATION DATES (when they expire)')
    print()
    
    print('💰 HOW OPTIONS WORK:')
    print('• Buy a CALL if you think stock will go UP')
    print('• Buy a PUT if you think stock will go DOWN')
    print('• You can make money if you\'re right about direction')
    print('• You lose the premium if you\'re wrong')
    print()
    
    print('📊 KEY TERMS:')
    print('• STRIKE PRICE: The price you can buy/sell at')
    print('• PREMIUM: Cost to buy the option')
    print('• EXPIRATION: When the option expires')
    print('• IN THE MONEY (ITM): Option has value')
    print('• OUT OF THE MONEY (OTM): Option has no value')
    print()

def explain_technical_indicators():
    """Explain technical indicators."""
    print('📈 TECHNICAL INDICATORS EXPLAINED:')
    print('-' * 35)
    print()
    
    print('🔍 RSI (Relative Strength Index):')
    print('• Measures if stock is OVERBOUGHT or OVERSOLD')
    print('• Scale: 0-100')
    print('• 0-30: OVERSOLD (might bounce up)')
    print('• 30-70: NORMAL range')
    print('• 70-100: OVERBOUGHT (might drop down)')
    print('• Think of it like a thermometer for stock price')
    print()
    
    print('📊 MACD (Moving Average Convergence Divergence):')
    print('• Shows MOMENTUM and TREND direction')
    print('• Positive MACD: UPWARD momentum')
    print('• Negative MACD: DOWNWARD momentum')
    print('• Think of it like a speedometer for stock movement')
    print()
    
    print('🎯 HOW TO READ THE RATINGS:')
    print('• BUY: Strong signal to buy (RSI < 30 + MACD > 0)')
    print('• SELL: Strong signal to sell (RSI > 70 + MACD < 0)')
    print('• HOLD: Wait for clearer signals')
    print('• Confidence: How reliable the signal is (0-100%)')
    print()

def explain_options_strategies():
    """Explain options strategies."""
    print('🎯 OPTIONS STRATEGIES EXPLAINED:')
    print('-' * 35)
    print()
    
    print('📈 CALL OPTIONS (Bullish Strategies):')
    print('• When to use: You think stock will go UP')
    print('• How it works: Buy the right to buy stock at lower price')
    print('• Example: Stock at $100, buy $105 call, stock goes to $110')
    print('• Profit: You can buy at $105, sell at $110 = $5 profit')
    print('• Risk: You lose premium if stock doesn\'t go up')
    print()
    
    print('📉 PUT OPTIONS (Bearish Strategies):')
    print('• When to use: You think stock will go DOWN')
    print('• How it works: Buy the right to sell stock at higher price')
    print('• Example: Stock at $100, buy $95 put, stock goes to $90')
    print('• Profit: You can sell at $95, buy at $90 = $5 profit')
    print('• Risk: You lose premium if stock doesn\'t go down')
    print()
    
    print('⚖️ STRADDLE (Volatility Strategies):')
    print('• When to use: You think stock will move BIG (up or down)')
    print('• How it works: Buy both call AND put at same strike')
    print('• Example: Buy $100 call AND $100 put')
    print('• Profit: If stock moves to $110 OR $90, you make money')
    print('• Risk: You lose if stock stays flat')
    print()

def show_live_examples():
    """Show live examples with current data."""
    print('📊 LIVE EXAMPLES WITH CURRENT DATA:')
    print('-' * 40)
    print()
    
    # Get some example stocks
    example_stocks = ['AAPL', 'MSFT', 'TSLA']
    
    for stock in example_stocks:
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
            
            print(f'📈 {stock} - Current Price: ${current_price:.2f}')
            print(f'   RSI: {rsi_val:.1f} ({"Oversold" if rsi_val < 30 else "Overbought" if rsi_val > 70 else "Normal"})')
            print(f'   MACD: {macd_val:.2f} ({"Positive" if macd_val > 0 else "Negative"} momentum)')
            
            # Generate strategy
            if rsi_val < 30 and macd_val > 0:
                strategy = f"BUY CALLS - Stock is oversold with positive momentum"
                strike = current_price * 1.02
                print(f'   Strategy: {strategy}')
                print(f'   Suggested Strike: ${strike:.2f}')
            elif rsi_val > 70 and macd_val < 0:
                strategy = f"BUY PUTS - Stock is overbought with negative momentum"
                strike = current_price * 0.98
                print(f'   Strategy: {strategy}')
                print(f'   Suggested Strike: ${strike:.2f}')
            else:
                strategy = f"WAIT - Mixed signals, consider straddle for volatility"
                print(f'   Strategy: {strategy}')
            
            print()
            
        except Exception as e:
            print(f"Error analyzing {stock}: {e}")
            continue

def explain_risk_management():
    """Explain risk management."""
    print('⚠️ RISK MANAGEMENT FOR BEGINNERS:')
    print('-' * 40)
    print()
    
    print('💰 MONEY MANAGEMENT:')
    print('• NEVER risk more than you can afford to lose')
    print('• Start with SMALL amounts ($100-500)')
    print('• Don\'t put all your money in one trade')
    print('• Set STOP LOSSES (maximum loss you\'ll accept)')
    print()
    
    print('📊 POSITION SIZING:')
    print('• Risk only 1-2% of your account per trade')
    print('• If you have $10,000, risk only $100-200 per trade')
    print('• This way you can survive many losing trades')
    print()
    
    print('⏰ TIME MANAGEMENT:')
    print('• Options have EXPIRATION DATES')
    print('• Don\'t buy options that expire too soon')
    print('• Give yourself at least 1-2 weeks')
    print('• Time decay works against you')
    print()
    
    print('🎯 EMOTIONAL CONTROL:')
    print('• Don\'t chase losses with bigger bets')
    print('• Don\'t get greedy after wins')
    print('• Stick to your plan')
    print('• Take profits when you have them')
    print()
    
    print('📚 EDUCATION:')
    print('• Learn before you trade')
    print('• Practice with paper trading first')
    print('• Start with simple strategies')
    print('• Don\'t try complex strategies until you understand basics')
    print()

if __name__ == "__main__":
    beginner_options_guide()
