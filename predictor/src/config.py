"""Configuration settings for the stock prediction system."""

import os
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

# Data sources configuration
@dataclass
class DataSourceConfig:
    """Configuration for data sources."""
    
    # API Keys (load from environment)
    polygon_api_key: Optional[str] = os.getenv("POLYGON_API_KEY")
    finnhub_api_key: Optional[str] = os.getenv("FINNHUB_API_KEY")
    twitter_bearer_token: Optional[str] = os.getenv("TWITTER_BEARER_TOKEN")
    reddit_client_id: Optional[str] = os.getenv("REDDIT_CLIENT_ID")
    reddit_client_secret: Optional[str] = os.getenv("REDDIT_CLIENT_SECRET")
    
    # Data endpoints
    polygon_base_url: str = "https://api.polygon.io"
    finnhub_base_url: str = "https://finnhub.io/api/v1"
    
    # Backup data sources
    yahoo_finance_enabled: bool = True
    rss_feeds_enabled: bool = True

# Feature engineering configuration
@dataclass
class FeatureConfig:
    """Configuration for feature engineering."""
    
    # Technical indicators
    rsi_window: int = 14
    macd_fast: int = 12
    macd_slow: int = 26
    macd_signal: int = 9
    vol_window: int = 20
    momentum_windows: List[int] = None
    
    # NLP settings
    max_article_length: int = 512
    sentiment_model: str = "ProsusAI/finbert"
    topic_keywords: Dict[str, List[str]] = None
    
    # Cross-sectional features
    zscore_windows: List[int] = None
    
    def __post_init__(self):
        if self.momentum_windows is None:
            self.momentum_windows = [1, 5, 20]
        if self.zscore_windows is None:
            self.zscore_windows = [5, 20]
        if self.topic_keywords is None:
            self.topic_keywords = {
                "earnings": ["earnings", "quarterly", "q1", "q2", "q3", "q4"],
                "guidance": ["guidance", "outlook", "forecast", "expects"],
                "merger": ["merger", "acquisition", "takeover", "deal"],
                "litigation": ["lawsuit", "settlement", "court", "legal"],
                "analyst": ["upgrade", "downgrade", "rating", "target price"]
            }

# Model configuration
@dataclass
class ModelConfig:
    """Configuration for ML models."""
    
    # LightGBM parameters
    lgb_params: Dict = None
    n_estimators: int = 800
    learning_rate: float = 0.02
    max_depth: int = -1
    num_leaves: int = 64
    subsample: float = 0.8
    colsample_bytree: float = 0.8
    random_state: int = 42
    
    # Validation
    n_splits: int = 5
    test_size: float = 0.2
    
    # Confidence thresholds
    abstain_low: float = 0.45
    abstain_high: float = 0.55
    
    def __post_init__(self):
        if self.lgb_params is None:
            self.lgb_params = {
                "n_estimators": self.n_estimators,
                "learning_rate": self.learning_rate,
                "max_depth": self.max_depth,
                "num_leaves": self.num_leaves,
                "subsample": self.subsample,
                "colsample_bytree": self.colsample_bytree,
                "random_state": self.random_state,
                "verbose": -1
            }

# Risk management configuration
@dataclass
class RiskConfig:
    """Risk management settings."""
    
    # Position limits
    max_positions_per_day: int = 50
    max_sector_weight: float = 0.3
    max_single_weight: float = 0.05
    
    # Transaction costs
    transaction_cost_bps: float = 10.0  # 10 basis points round trip
    
    # Confidence thresholds
    min_confidence: float = 0.6
    abstain_range: tuple = (0.45, 0.55)
    
    # Universe constraints
    min_market_cap: float = 1e9  # $1B
    min_volume: float = 100000  # 100k shares
    exclude_sectors: List[str] = None
    
    def __post_init__(self):
        if self.exclude_sectors is None:
            self.exclude_sectors = []

# Backtesting configuration
@dataclass
class BacktestConfig:
    """Backtesting configuration."""
    
    # Time periods
    train_start: str = "2020-01-01"
    train_end: str = "2022-12-31"
    test_start: str = "2023-01-01"
    test_end: str = "2023-12-31"
    
    # Walk-forward parameters
    retrain_frequency: str = "quarterly"  # monthly, quarterly, yearly
    lookback_months: int = 24
    
    # Performance metrics
    benchmark: str = "SPY"
    risk_free_rate: float = 0.02  # 2% annual
    
    # Reporting
    generate_reports: bool = True
    report_format: str = "html"

# Universe configuration
@dataclass
class UniverseConfig:
    """Stock universe configuration."""
    
    # Primary universe
    universe_type: str = "sp500"  # sp500, nasdaq100, custom
    custom_tickers: List[str] = None
    
    # Filters
    min_price: float = 5.0
    min_volume: float = 100000
    exclude_etfs: bool = True
    exclude_reits: bool = False
    
    # Rebalancing
    rebalance_frequency: str = "monthly"  # daily, weekly, monthly, quarterly

# Global configuration instance
data_config = DataSourceConfig()
feature_config = FeatureConfig()
model_config = ModelConfig()
risk_config = RiskConfig()
backtest_config = BacktestConfig()
universe_config = UniverseConfig()

# Feature names for consistency
TECHNICAL_FEATURES = [
    "ret_1d", "ret_5d", "ret_20d", "vol_20d", "rsi_14", 
    "macd", "macd_signal", "gap_open", "atr", "beta_sector"
]

NEWS_FEATURES = [
    "news_count", "sentiment_mean", "sentiment_median", "sentiment_max",
    "topic_earnings", "topic_guidance", "topic_merger", "topic_litigation"
]

SOCIAL_FEATURES = [
    "reddit_mentions", "twitter_mentions", "social_sentiment", 
    "mention_velocity", "unique_users"
]

MACRO_FEATURES = [
    "vix", "dgs2", "dgs10", "dxy", "earnings_day", "fomc_week", "opex_week"
]

# Target columns
TARGET_DIR = "y_dir"
TARGET_MOVE = "y_move"

# Data file patterns
PRICE_FILE_PATTERN = "prices_{date}.parquet"
NEWS_FILE_PATTERN = "news_{date}.parquet"
SOCIAL_FILE_PATTERN = "social_{date}.parquet"
FEATURES_FILE_PATTERN = "features_{date}.parquet"
PREDICTIONS_FILE_PATTERN = "predictions_{date}.csv"
