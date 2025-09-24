"""Tests for technical indicators."""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add src to path
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from src.features.tech import (
    rsi, macd, atr, bollinger_bands, stochastic, williams_r,
    make_technicals, add_cross_sectional_features, clean_technicals
)


@pytest.fixture
def sample_price_data():
    """Create sample price data for testing."""
    dates = pd.date_range('2023-01-01', '2023-12-31', freq='D')
    tickers = ['AAPL', 'MSFT', 'GOOGL']
    
    data = []
    for ticker in tickers:
        for date in dates:
            # Generate realistic price data
            base_price = 100 if ticker == 'AAPL' else 200 if ticker == 'MSFT' else 150
            price_change = np.random.normal(0, 0.02)  # 2% daily volatility
            price = base_price * (1 + price_change)
            
            data.append({
                'date': date,
                'ticker': ticker,
                'open': price * (1 + np.random.normal(0, 0.005)),
                'high': price * (1 + abs(np.random.normal(0, 0.01))),
                'low': price * (1 - abs(np.random.normal(0, 0.01))),
                'close': price,
                'volume': np.random.randint(1000000, 10000000)
            })
    
    df = pd.DataFrame(data)
    df = df.set_index(['date', 'ticker'])
    return df


def test_rsi():
    """Test RSI calculation."""
    # Create simple price series
    prices = pd.Series([100, 102, 101, 103, 105, 104, 106, 108, 107, 109])
    
    rsi_values = rsi(prices, window=5)
    
    # Check that RSI values are between 0 and 100
    assert all(0 <= val <= 100 for val in rsi_values.dropna())
    
    # Check that RSI is calculated for all values
    assert len(rsi_values) == len(prices)


def test_macd():
    """Test MACD calculation."""
    # Create simple price series
    prices = pd.Series([100, 102, 101, 103, 105, 104, 106, 108, 107, 109])
    
    macd_line, signal_line, histogram = macd(prices)
    
    # Check that all series have the same length
    assert len(macd_line) == len(prices)
    assert len(signal_line) == len(prices)
    assert len(histogram) == len(prices)
    
    # Check that histogram equals macd - signal
    assert np.allclose(histogram, macd_line - signal_line, rtol=1e-10)


def test_atr():
    """Test ATR calculation."""
    high = pd.Series([102, 103, 104, 105, 106])
    low = pd.Series([98, 99, 100, 101, 102])
    close = pd.Series([100, 101, 102, 103, 104])
    
    atr_values = atr(high, low, close, window=3)
    
    # Check that ATR values are positive
    assert all(val > 0 for val in atr_values.dropna())
    
    # Check that ATR is calculated for all values
    assert len(atr_values) == len(high)


def test_bollinger_bands():
    """Test Bollinger Bands calculation."""
    prices = pd.Series([100, 102, 101, 103, 105, 104, 106, 108, 107, 109])
    
    upper, middle, lower = bollinger_bands(prices, window=5)
    
    # Check that all bands have the same length
    assert len(upper) == len(prices)
    assert len(middle) == len(prices)
    assert len(lower) == len(prices)
    
    # Check that upper >= middle >= lower
    assert all(upper >= middle)
    assert all(middle >= lower)


def test_make_technicals(sample_price_data):
    """Test technical indicators calculation."""
    df_tech = make_technicals(sample_price_data)
    
    # Check that technical indicators are added
    expected_cols = ['ret_1d', 'ret_5d', 'ret_20d', 'vol_20d', 'rsi_14', 'macd', 'macd_signal']
    for col in expected_cols:
        assert col in df_tech.columns
    
    # Check that all values are finite
    numeric_cols = df_tech.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        assert not df_tech[col].isnull().all(), f"Column {col} is all NaN"
        assert not np.isinf(df_tech[col]).any(), f"Column {col} has infinite values"


def test_add_cross_sectional_features(sample_price_data):
    """Test cross-sectional features."""
    df_tech = make_technicals(sample_price_data)
    df_cross = add_cross_sectional_features(df_tech.reset_index(), 'date')
    
    # Check that cross-sectional features are added
    expected_cols = ['ret_1d_rank', 'ret_1d_zscore', 'vol_20d_rank', 'vol_20d_zscore']
    for col in expected_cols:
        assert col in df_cross.columns
    
    # Check that ranks are between 0 and 1
    rank_cols = [col for col in df_cross.columns if col.endswith('_rank')]
    for col in rank_cols:
        assert df_cross[col].min() >= 0
        assert df_cross[col].max() <= 1


def test_clean_technicals(sample_price_data):
    """Test technical indicators cleaning."""
    df_tech = make_technicals(sample_price_data)
    
    # Add some problematic values
    df_tech.loc[df_tech.index[0], 'ret_1d'] = np.inf
    df_tech.loc[df_tech.index[1], 'vol_20d'] = -np.inf
    
    df_clean = clean_technicals(df_tech)
    
    # Check that infinite values are handled
    numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        assert not np.isinf(df_clean[col]).any(), f"Column {col} has infinite values"
    
    # Check that the DataFrame is not empty
    assert not df_clean.empty


def test_technical_indicators_edge_cases():
    """Test technical indicators with edge cases."""
    # Test with all NaN values
    prices_nan = pd.Series([np.nan] * 10)
    rsi_nan = rsi(prices_nan)
    assert rsi_nan.isnull().all()
    
    # Test with constant prices
    prices_constant = pd.Series([100] * 10)
    rsi_constant = rsi(prices_constant)
    assert all(val == 50 for val in rsi_constant.dropna())  # RSI should be 50 for constant prices
    
    # Test with single value
    prices_single = pd.Series([100])
    rsi_single = rsi(prices_single)
    assert len(rsi_single) == 1


def test_technical_indicators_performance(sample_price_data):
    """Test technical indicators performance."""
    import time
    
    start_time = time.time()
    df_tech = make_technicals(sample_price_data)
    end_time = time.time()
    
    # Check that calculation is reasonably fast (less than 1 second for this data size)
    assert end_time - start_time < 1.0, "Technical indicators calculation is too slow"
    
    # Check that we get reasonable results
    assert not df_tech.empty
    assert len(df_tech) == len(sample_price_data)
