#!/usr/bin/env python3
"""Simple test script for the stock prediction system."""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# Add predictor/src to path
sys.path.append(str(Path(__file__).parent / 'predictor' / 'src'))

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        import config
        print("✓ Config imported")
    except Exception as e:
        print(f"✗ Config import failed: {e}")
        return False
    
    try:
        from ingest.prices import ingest_sp500_data
        print("✓ Price ingestion imported")
    except Exception as e:
        print(f"✗ Price ingestion import failed: {e}")
        return False
    
    try:
        from features.tech import make_technicals
        print("✓ Technical features imported")
    except Exception as e:
        print(f"✗ Technical features import failed: {e}")
        return False
    
    try:
        from features.nlp import SimpleSentimentAnalyzer
        print("✓ NLP features imported")
    except Exception as e:
        print(f"✗ NLP features import failed: {e}")
        return False
    
    try:
        from labels.targets import make_targets
        print("✓ Target generation imported")
    except Exception as e:
        print(f"✗ Target generation import failed: {e}")
        return False
    
    try:
        from models.train import StockPredictor
        print("✓ Model training imported")
    except Exception as e:
        print(f"✗ Model training import failed: {e}")
        return False
    
    try:
        from models.infer import StockInference
        print("✓ Model inference imported")
    except Exception as e:
        print(f"✗ Model inference import failed: {e}")
        return False
    
    try:
        from utils.io import load_data, save_data
        print("✓ Utilities imported")
    except Exception as e:
        print(f"✗ Utilities import failed: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic functionality."""
    print("\nTesting basic functionality...")
    
    try:
        # Test technical indicators
        from features.tech import rsi, macd
        
        # Create sample data
        prices = pd.Series([100, 102, 101, 103, 105, 104, 106, 108, 107, 109])
        
        # Test RSI
        rsi_values = rsi(prices, window=5)
        print(f"✓ RSI calculation: {len(rsi_values)} values")
        
        # Test MACD
        macd_line, signal_line, histogram = macd(prices)
        print(f"✓ MACD calculation: {len(macd_line)} values")
        
    except Exception as e:
        print(f"✗ Technical indicators failed: {e}")
        return False
    
    try:
        # Test sentiment analysis
        from features.nlp import SimpleSentimentAnalyzer
        
        analyzer = SimpleSentimentAnalyzer()
        sentiment = analyzer.analyze("This stock is looking great!")
        print(f"✓ Sentiment analysis: {sentiment}")
        
    except Exception as e:
        print(f"✗ Sentiment analysis failed: {e}")
        return False
    
    try:
        # Test target generation
        from labels.targets import make_targets
        
        # Create sample price data
        dates = pd.date_range('2023-01-01', periods=10, freq='D')
        tickers = ['AAPL', 'MSFT']
        
        data = []
        for date in dates:
            for ticker in tickers:
                data.append({
                    'date': date,
                    'ticker': ticker,
                    'open': 100 + np.random.normal(0, 2),
                    'high': 102 + np.random.normal(0, 2),
                    'low': 98 + np.random.normal(0, 2),
                    'close': 100 + np.random.normal(0, 2),
                    'volume': 1000000
                })
        
        df = pd.DataFrame(data)
        df = df.set_index(['date', 'ticker'])
        
        targets = make_targets(df)
        print(f"✓ Target generation: {targets.shape}")
        
    except Exception as e:
        print(f"✗ Target generation failed: {e}")
        return False
    
    return True

def test_data_download():
    """Test data download functionality."""
    print("\nTesting data download...")
    
    try:
        from ingest.prices import ingest_sp500_data
        
        # Download a small amount of data
        df_prices = ingest_sp500_data(
            start_date='2023-12-01',
            end_date='2023-12-31',
            output_path='test_prices.parquet'
        )
        
        if not df_prices.empty:
            print(f"✓ Data download: {df_prices.shape}")
            print(f"  Date range: {df_prices.index.get_level_values(0).min()} to {df_prices.index.get_level_values(0).max()}")
            print(f"  Tickers: {df_prices.index.get_level_values(1).nunique()}")
            return True
        else:
            print("✗ No data downloaded")
            return False
            
    except Exception as e:
        print(f"✗ Data download failed: {e}")
        return False

def main():
    """Main test function."""
    print("=" * 60)
    print("STOCK PREDICTION SYSTEM - TEST")
    print("=" * 60)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed")
        return
    
    # Test basic functionality
    if not test_basic_functionality():
        print("\n❌ Basic functionality tests failed")
        return
    
    # Test data download
    if not test_data_download():
        print("\n❌ Data download test failed")
        return
    
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("The stock prediction system is ready to use.")
    print("=" * 60)
    
    print("\nNext steps:")
    print("1. Run the quick start script: python3 predictor/scripts/quick_start.py")
    print("2. Run the backtest script: python3 predictor/scripts/run_backtest.py")
    print("3. Run the daily inference script: python3 predictor/scripts/run_daily_infer.py")
    print("4. Open the example notebook: jupyter notebook predictor/notebooks/example_usage.ipynb")

if __name__ == "__main__":
    main()
