"""Technical indicator calculations for stock prediction."""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import warnings

warnings.filterwarnings("ignore", category=RuntimeWarning)


def rsi(series: pd.Series, window: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI).
    
    Args:
        series: Price series
        window: RSI window period
        
    Returns:
        RSI values
    """
    delta = series.diff()
    gain = (delta.clip(lower=0)).ewm(alpha=1/window, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/window, adjust=False).mean()
    
    # Avoid division by zero
    rs = gain / (loss.replace(0, np.nan))
    rsi_values = 100 - (100 / (1 + rs))
    
    return rsi_values.fillna(50)  # Neutral RSI when no data


def macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate MACD (Moving Average Convergence Divergence).
    
    Args:
        series: Price series
        fast: Fast EMA period
        slow: Slow EMA period
        signal: Signal line EMA period
        
    Returns:
        Tuple of (MACD line, Signal line, Histogram)
    """
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    
    return macd_line, signal_line, histogram


def atr(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 14) -> pd.Series:
    """
    Calculate Average True Range (ATR).
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        window: ATR window period
        
    Returns:
        ATR values
    """
    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr_values = true_range.rolling(window=window).mean()
    
    return atr_values


def bollinger_bands(series: pd.Series, window: int = 20, num_std: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Calculate Bollinger Bands.
    
    Args:
        series: Price series
        window: Moving average window
        num_std: Number of standard deviations
        
    Returns:
        Tuple of (Upper band, Middle band, Lower band)
    """
    middle = series.rolling(window=window).mean()
    std = series.rolling(window=window).std()
    
    upper = middle + (std * num_std)
    lower = middle - (std * num_std)
    
    return upper, middle, lower


def stochastic(high: pd.Series, low: pd.Series, close: pd.Series, 
               k_window: int = 14, d_window: int = 3) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate Stochastic Oscillator.
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        k_window: %K window period
        d_window: %D window period
        
    Returns:
        Tuple of (%K, %D)
    """
    lowest_low = low.rolling(window=k_window).min()
    highest_high = high.rolling(window=k_window).max()
    
    k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
    d_percent = k_percent.rolling(window=d_window).mean()
    
    return k_percent, d_percent


def williams_r(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 14) -> pd.Series:
    """
    Calculate Williams %R.
    
    Args:
        high: High prices
        low: Low prices
        close: Close prices
        window: Williams %R window period
        
    Returns:
        Williams %R values
    """
    highest_high = high.rolling(window=window).max()
    lowest_low = low.rolling(window=window).min()
    
    williams_r = -100 * ((highest_high - close) / (highest_high - lowest_low))
    
    return williams_r


def make_technicals(df_px: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate comprehensive technical indicators.
    
    Args:
        df_px: DataFrame with MultiIndex (date, ticker) and columns:
               ["open", "high", "low", "close", "volume"]
    
    Returns:
        DataFrame with technical indicators added
    """
    out = df_px.copy()
    
    # Group by ticker for calculations
    grouped = out.groupby(level=1)
    
    # Price returns
    out["ret_1d"] = grouped["close"].pct_change(1)
    out["ret_5d"] = grouped["close"].pct_change(5)
    out["ret_20d"] = grouped["close"].pct_change(20)
    
    # Volatility
    out["vol_20d"] = grouped["ret_1d"].rolling(20).std()
    out["vol_5d"] = grouped["ret_1d"].rolling(5).std()
    
    # RSI
    out["rsi_14"] = grouped["close"].apply(rsi, window=14)
    out["rsi_7"] = grouped["close"].apply(rsi, window=7)
    
    # MACD
    macd_results = grouped["close"].apply(
        lambda x: macd(x, fast=12, slow=26, signal=9)
    )
    out["macd"] = macd_results.apply(lambda x: x[0])
    out["macd_signal"] = macd_results.apply(lambda x: x[1])
    out["macd_histogram"] = macd_results.apply(lambda x: x[2])
    
    # Bollinger Bands
    bb_results = grouped["close"].apply(
        lambda x: bollinger_bands(x, window=20, num_std=2.0)
    )
    out["bb_upper"] = bb_results.apply(lambda x: x[0])
    out["bb_middle"] = bb_results.apply(lambda x: x[1])
    out["bb_lower"] = bb_results.apply(lambda x: x[2])
    out["bb_width"] = (out["bb_upper"] - out["bb_lower"]) / out["bb_middle"]
    out["bb_position"] = (out["close"] - out["bb_lower"]) / (out["bb_upper"] - out["bb_lower"])
    
    # ATR
    out["atr_14"] = grouped.apply(
        lambda x: atr(x["high"], x["low"], x["close"], window=14)
    ).reset_index(level=0, drop=True)
    
    # Stochastic
    stoch_results = grouped.apply(
        lambda x: stochastic(x["high"], x["low"], x["close"], k_window=14, d_window=3)
    )
    out["stoch_k"] = stoch_results.apply(lambda x: x[0])
    out["stoch_d"] = stoch_results.apply(lambda x: x[1])
    
    # Williams %R
    out["williams_r"] = grouped.apply(
        lambda x: williams_r(x["high"], x["low"], x["close"], window=14)
    ).reset_index(level=0, drop=True)
    
    # Gap analysis
    out["gap_open"] = (out["open"] / grouped["close"].shift(1)) - 1
    out["gap_close"] = (out["close"] / out["open"]) - 1
    
    # Volume indicators
    out["volume_sma_20"] = grouped["volume"].rolling(20).mean()
    out["volume_ratio"] = out["volume"] / out["volume_sma_20"]
    
    # Price momentum
    out["momentum_5"] = grouped["close"].pct_change(5)
    out["momentum_10"] = grouped["close"].pct_change(10)
    out["momentum_20"] = grouped["close"].pct_change(20)
    
    # Price acceleration
    out["acceleration"] = grouped["ret_1d"].diff()
    
    # Support/Resistance levels (simplified)
    out["resistance_20"] = grouped["high"].rolling(20).max()
    out["support_20"] = grouped["low"].rolling(20).min()
    out["price_position"] = (out["close"] - out["support_20"]) / (out["resistance_20"] - out["support_20"])
    
    return out


def calculate_sector_relative_features(df_px: pd.DataFrame, sector_etf: str = "XLK") -> pd.DataFrame:
    """
    Calculate sector-relative features.
    
    Args:
        df_px: Price DataFrame
        sector_etf: Sector ETF ticker for relative strength
        
    Returns:
        DataFrame with sector-relative features
    """
    out = df_px.copy()
    
    # This would require sector ETF data - placeholder for now
    # In practice, you'd need to load sector ETF prices and calculate:
    # - Relative strength vs sector
    # - Beta to sector
    # - Sector momentum
    
    # Placeholder columns
    out["beta_sector"] = np.nan
    out["relative_strength"] = np.nan
    out["sector_momentum"] = np.nan
    
    return out


def add_cross_sectional_features(df: pd.DataFrame, date_col: str = "date") -> pd.DataFrame:
    """
    Add cross-sectional features (rankings, z-scores within each date).
    
    Args:
        df: DataFrame with features
        date_col: Date column name
        
    Returns:
        DataFrame with cross-sectional features
    """
    out = df.copy()
    
    # Features to rank cross-sectionally
    rank_features = ["ret_1d", "ret_5d", "ret_20d", "vol_20d", "rsi_14", "volume_ratio"]
    
    for feature in rank_features:
        if feature in out.columns:
            # Percentile rank within each date
            out[f"{feature}_rank"] = out.groupby(date_col)[feature].rank(pct=True)
            
            # Z-score within each date
            out[f"{feature}_zscore"] = out.groupby(date_col)[feature].transform(
                lambda x: (x - x.mean()) / x.std()
            )
    
    return out


def clean_technicals(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean technical indicators by handling outliers and missing values.
    
    Args:
        df: DataFrame with technical indicators
        
    Returns:
        Cleaned DataFrame
    """
    out = df.copy()
    
    # Replace infinite values with NaN
    out = out.replace([np.inf, -np.inf], np.nan)
    
    # Cap extreme values
    numeric_cols = out.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        if col in out.columns:
            # Cap at 99th percentile
            upper_bound = out[col].quantile(0.99)
            lower_bound = out[col].quantile(0.01)
            
            out[col] = out[col].clip(lower=lower_bound, upper=upper_bound)
    
    # Forward fill missing values (with limit)
    out = out.fillna(method='ffill', limit=5)
    
    # Drop rows with too many missing values
    missing_threshold = 0.5  # Drop if more than 50% missing
    out = out.dropna(thresh=int(len(out.columns) * (1 - missing_threshold)))
    
    return out
