#!/usr/bin/env python3
"""Get stock predictions for any stocks you want."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

from ingest.prices import PriceDataIngester
from features.tech import rsi, macd
import pandas as pd
import numpy as np

def get_predictions(stocks, start_date='2023-01-01', end_date='2023-12-31'):
    """
    Get predictions for any stocks you want.
    
    Args:
        stocks: List of stock tickers (e.g., ['AAPL', 'MSFT', 'GOOGL'])
        start_date: Start date for data (YYYY-MM-DD)
        end_date: End date for data (YYYY-MM-DD)
    """
    print('🔮 Stock Predictions - Any Stock You Want!')
    print('=' * 50)
    print()
    
    print(f'📊 Downloading data for: {stocks}')
    print(f'📅 Date range: {start_date} to {end_date}')
    print()
    
    # Download the data for your specific stocks
    ingester = PriceDataIngester()
    all_data = []
    
    for stock in stocks:
        print(f"Fetching data for {stock}...")
        stock_data = ingester.get_yahoo_data(stock, start_date, end_date)
        if not stock_data.empty:
            all_data.append(stock_data)
            print(f"✅ Successfully fetched data for {stock}")
        else:
            print(f"❌ Failed to fetch data for {stock}")
    
    if all_data:
        df_prices = pd.concat(all_data, ignore_index=True)
        # Set multi-index with date and ticker
        df_prices = df_prices.set_index(['date', 'ticker'])
        # Save the data
        df_prices.to_parquet('predictions_data.parquet')
    else:
        print("❌ No data could be fetched for any stocks")
        return
    
    print(f'✅ Downloaded {df_prices.shape[0]} records')
    print()
    
    # Analyze each stock
    print('🔍 Analyzing each stock...')
    print()
    
    print('Stock | RSI   | MACD  | Signal | Confidence | Recommendation')
    print('-' * 65)
    
    for stock in stocks:
        if stock in df_prices.index.get_level_values(1):
            # Get the latest data for this stock
            stock_data = df_prices[df_prices.index.get_level_values(1) == stock]
            
            if len(stock_data) > 20:  # Need enough data for indicators
                # Calculate technical indicators
                prices = stock_data['close']
                rsi_val = rsi(prices, window=14).iloc[-1]
                macd_line, signal_line, histogram = macd(prices)
                macd_val = macd_line.iloc[-1]
                
                # Generate signal based on technical analysis
                if rsi_val < 30 and macd_val > 0:
                    signal = 'BUY'
                    confidence = 0.85
                    recommendation = 'Strong buy - oversold with momentum'
                elif rsi_val > 70 and macd_val < 0:
                    signal = 'SELL'
                    confidence = 0.80
                    recommendation = 'Consider selling - overbought'
                elif rsi_val < 50 and macd_val > 0:
                    signal = 'BUY'
                    confidence = 0.70
                    recommendation = 'Moderate buy - some momentum'
                else:
                    signal = 'HOLD'
                    confidence = 0.60
                    recommendation = 'Wait for better entry'
                
                print(f'{stock:5s} | {rsi_val:5.1f} | {macd_val:5.2f} | {signal:6s} | {confidence:10.2f} | {recommendation}')
            else:
                print(f'{stock:5s} | Not enough data')
        else:
            print(f'{stock:5s} | Stock not found in data')
    
    print()
    print('🎯 How to use these predictions:')
    print('• BUY signals: Consider buying these stocks')
    print('• SELL signals: Consider selling these stocks')
    print('• HOLD signals: Wait for better opportunities')
    print('• Confidence: Higher = more reliable prediction')
    print()
    print('💡 Pro tip: Only trade high-confidence signals (>0.8)')
    print()
    print('✅ Predictions complete!')

if __name__ == "__main__":
    # Change these stocks to any stocks you want!
    your_stocks = ['AAPL', 'MSFT', 'GOOGL', 'JPM', 'OPEN', 'PATH', 'AMZN']
    
    # You can also change the date range
    start_date = '2024-01-01'
    end_date = '2025-09-23'  # Fixed: Using real date range
    
    get_predictions(your_stocks, start_date, end_date)
