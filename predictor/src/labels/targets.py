"""Target generation for stock prediction models."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta


def make_targets(df_px: pd.DataFrame, 
                 target_horizon: int = 1,
                 direction_threshold: float = 0.0) -> pd.DataFrame:
    """
    Generate prediction targets from price data.
    
    Args:
        df_px: DataFrame with MultiIndex (date, ticker) and price columns
        target_horizon: Number of days ahead to predict (default: 1)
        direction_threshold: Minimum return to classify as "up" (default: 0.0)
        
    Returns:
        DataFrame with target variables
    """
    out = df_px.copy()
    
    # Ensure we have the required columns
    required_cols = ['open', 'high', 'low', 'close', 'volume']
    missing_cols = [col for col in required_cols if col not in out.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    
    # Calculate next-day returns
    next_close = out.groupby(level=1)["close"].shift(-target_horizon)
    current_close = out["close"]
    
    # Next-day percentage return
    y_move = (next_close - current_close) / current_close
    
    # Direction target (binary classification)
    y_dir = (y_move > direction_threshold).astype(int)
    
    # Additional target variants
    y_dir_strong = (y_move > 0.01).astype(int)  # Strong up (>1%)
    y_dir_weak = (y_move > 0.005).astype(int)   # Weak up (>0.5%)
    
    # Volatility target
    y_vol = out.groupby(level=1)["close"].pct_change().rolling(20).std().shift(-target_horizon)
    
    # High-low range target
    next_high = out.groupby(level=1)["high"].shift(-target_horizon)
    next_low = out.groupby(level=1)["low"].shift(-target_horizon)
    y_range = (next_high - next_low) / current_close
    
    # Gap target (next open vs current close)
    next_open = out.groupby(level=1)["open"].shift(-target_horizon)
    y_gap = (next_open - current_close) / current_close
    
    # Create targets DataFrame
    targets = pd.DataFrame({
        'y_dir': y_dir,
        'y_dir_strong': y_dir_strong,
        'y_dir_weak': y_dir_weak,
        'y_move': y_move,
        'y_vol': y_vol,
        'y_range': y_range,
        'y_gap': y_gap
    }, index=out.index)
    
    return targets


def create_regime_targets(df_px: pd.DataFrame, 
                         regime_windows: List[int] = [5, 10, 20]) -> pd.DataFrame:
    """
    Create regime-based targets for different market conditions.
    
    Args:
        df_px: Price DataFrame
        regime_windows: Windows for regime classification
        
    Returns:
        DataFrame with regime targets
    """
    out = df_px.copy()
    
    # Calculate market regime indicators
    for window in regime_windows:
        # Rolling volatility
        out[f'vol_{window}'] = out.groupby(level=1)['close'].pct_change().rolling(window).std()
        
        # Rolling momentum
        out[f'momentum_{window}'] = out.groupby(level=1)['close'].pct_change(window)
        
        # Regime classification
        vol_percentile = out.groupby(level=0)[f'vol_{window}'].rank(pct=True)
        momentum_percentile = out.groupby(level=0)[f'momentum_{window}'].rank(pct=True)
        
        # High vol regime
        out[f'high_vol_regime_{window}'] = (vol_percentile > 0.8).astype(int)
        
        # Low vol regime
        out[f'low_vol_regime_{window}'] = (vol_percentile < 0.2).astype(int)
        
        # Bull market regime
        out[f'bull_regime_{window}'] = (momentum_percentile > 0.8).astype(int)
        
        # Bear market regime
        out[f'bear_regime_{window}'] = (momentum_percentile < 0.2).astype(int)
    
    return out


def create_sector_relative_targets(df_px: pd.DataFrame, 
                                  sector_etf: str = "SPY") -> pd.DataFrame:
    """
    Create sector-relative targets.
    
    Args:
        df_px: Price DataFrame
        sector_etf: Sector ETF ticker
        
    Returns:
        DataFrame with sector-relative targets
    """
    out = df_px.copy()
    
    # This would require sector ETF data
    # For now, create placeholder columns
    out['y_relative_move'] = np.nan
    out['y_relative_dir'] = np.nan
    out['y_alpha'] = np.nan
    
    return out


def create_volatility_targets(df_px: pd.DataFrame) -> pd.DataFrame:
    """
    Create volatility-based targets.
    
    Args:
        df_px: Price DataFrame
        
    Returns:
        DataFrame with volatility targets
    """
    out = df_px.copy()
    
    # Realized volatility (next N days)
    for horizon in [1, 3, 5, 10]:
        future_returns = out.groupby(level=1)['close'].pct_change().shift(-horizon)
        out[f'y_realized_vol_{horizon}'] = future_returns.rolling(horizon).std()
    
    # Volatility regime changes
    current_vol = out.groupby(level=1)['close'].pct_change().rolling(20).std()
    future_vol = current_vol.shift(-1)
    out['y_vol_change'] = future_vol - current_vol
    out['y_vol_regime_change'] = (out['y_vol_change'] > 0).astype(int)
    
    return out


def create_momentum_targets(df_px: pd.DataFrame) -> pd.DataFrame:
    """
    Create momentum-based targets.
    
    Args:
        df_px: Price DataFrame
        
    Returns:
        DataFrame with momentum targets
    """
    out = df_px.copy()
    
    # Price momentum over different horizons
    for horizon in [1, 3, 5, 10, 20]:
        out[f'y_momentum_{horizon}'] = out.groupby(level=1)['close'].pct_change(horizon).shift(-1)
    
    # Momentum persistence
    current_momentum = out.groupby(level=1)['close'].pct_change(5)
    future_momentum = current_momentum.shift(-1)
    out['y_momentum_persistence'] = (current_momentum * future_momentum > 0).astype(int)
    
    # Momentum reversal
    out['y_momentum_reversal'] = (current_momentum * future_momentum < 0).astype(int)
    
    return out


def create_volume_targets(df_px: pd.DataFrame) -> pd.DataFrame:
    """
    Create volume-based targets.
    
    Args:
        df_px: Price DataFrame
        
    Returns:
        DataFrame with volume targets
    """
    out = df_px.copy()
    
    # Volume momentum
    for horizon in [1, 3, 5]:
        out[f'y_volume_momentum_{horizon}'] = out.groupby(level=1)['volume'].pct_change(horizon).shift(-1)
    
    # Volume-price relationship
    price_change = out.groupby(level=1)['close'].pct_change()
    volume_change = out.groupby(level=1)['volume'].pct_change()
    out['y_volume_price_correlation'] = price_change.rolling(20).corr(volume_change).shift(-1)
    
    # Abnormal volume
    volume_ma = out.groupby(level=1)['volume'].rolling(20).mean()
    out['y_abnormal_volume'] = (out['volume'] / volume_ma).shift(-1)
    
    return out


def create_comprehensive_targets(df_px: pd.DataFrame) -> pd.DataFrame:
    """
    Create comprehensive set of targets for multi-task learning.
    
    Args:
        df_px: Price DataFrame
        
    Returns:
        DataFrame with all target variables
    """
    # Start with basic targets
    targets = make_targets(df_px)
    
    # Add regime targets
    regime_targets = create_regime_targets(df_px)
    targets = pd.concat([targets, regime_targets], axis=1)
    
    # Add volatility targets
    vol_targets = create_volatility_targets(df_px)
    targets = pd.concat([targets, vol_targets], axis=1)
    
    # Add momentum targets
    momentum_targets = create_momentum_targets(df_px)
    targets = pd.concat([targets, momentum_targets], axis=1)
    
    # Add volume targets
    volume_targets = create_volume_targets(df_px)
    targets = pd.concat([targets, volume_targets], axis=1)
    
    return targets


def validate_targets(df_targets: pd.DataFrame) -> Dict[str, any]:
    """
    Validate target variables for data quality.
    
    Args:
        df_targets: Targets DataFrame
        
    Returns:
        Dictionary with validation results
    """
    validation_results = {}
    
    # Check for missing values
    missing_counts = df_targets.isnull().sum()
    validation_results['missing_values'] = missing_counts.to_dict()
    
    # Check for infinite values
    inf_counts = np.isinf(df_targets.select_dtypes(include=[np.number])).sum()
    validation_results['infinite_values'] = inf_counts.to_dict()
    
    # Check target distributions
    target_cols = [col for col in df_targets.columns if col.startswith('y_')]
    distributions = {}
    
    for col in target_cols:
        if col in df_targets.columns:
            distributions[col] = {
                'mean': df_targets[col].mean(),
                'std': df_targets[col].std(),
                'min': df_targets[col].min(),
                'max': df_targets[col].max(),
                'q25': df_targets[col].quantile(0.25),
                'q75': df_targets[col].quantile(0.75)
            }
    
    validation_results['distributions'] = distributions
    
    # Check for data leakage (future information)
    # This would require more sophisticated analysis in practice
    
    return validation_results


def create_target_weights(df_targets: pd.DataFrame, 
                         weight_method: str = "inverse_frequency") -> pd.Series:
    """
    Create sample weights for imbalanced targets.
    
    Args:
        df_targets: Targets DataFrame
        weight_method: Method for calculating weights
        
    Returns:
        Series with sample weights
    """
    if weight_method == "inverse_frequency":
        # Calculate inverse frequency weights for binary targets
        binary_cols = [col for col in df_targets.columns if col.startswith('y_dir')]
        weights = pd.Series(1.0, index=df_targets.index)
        
        for col in binary_cols:
            if col in df_targets.columns:
                class_counts = df_targets[col].value_counts()
                if len(class_counts) == 2:
                    # Binary classification
                    total = len(df_targets)
                    weights_col = df_targets[col].map(lambda x: total / (2 * class_counts[x]))
                    weights *= weights_col
        
        return weights / weights.mean()  # Normalize to mean 1
    
    elif weight_method == "uniform":
        return pd.Series(1.0, index=df_targets.index)
    
    else:
        raise ValueError(f"Unknown weight method: {weight_method}")
