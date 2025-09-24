"""Feature building pipeline for stock prediction."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import warnings

from .tech import make_technicals, add_cross_sectional_features, clean_technicals
from .nlp import NewsAnalyzer, SocialMediaAnalyzer, aggregate_daily_sentiment
from labels.targets import make_targets, create_comprehensive_targets

warnings.filterwarnings("ignore", category=UserWarning)


class FeatureBuilder:
    """Feature building pipeline for stock prediction."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize feature builder.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.news_analyzer = NewsAnalyzer()
        self.social_analyzer = SocialMediaAnalyzer()
        
    def build_technical_features(self, df_px: pd.DataFrame) -> pd.DataFrame:
        """
        Build technical features from price data.
        
        Args:
            df_px: Price DataFrame with MultiIndex (date, ticker)
            
        Returns:
            DataFrame with technical features
        """
        print("Building technical features...")
        
        # Calculate technical indicators
        df_tech = make_technicals(df_px)
        
        # Add cross-sectional features
        df_tech = add_cross_sectional_features(df_tech.reset_index(), 'date')
        df_tech = df_tech.set_index(['date', 'ticker'])
        
        # Clean technical features
        df_tech = clean_technicals(df_tech)
        
        print(f"Technical features built: {df_tech.shape}")
        return df_tech
    
    def build_news_features(self, df_news: pd.DataFrame) -> pd.DataFrame:
        """
        Build news features from news data.
        
        Args:
            df_news: News DataFrame with MultiIndex (date, ticker)
            
        Returns:
            DataFrame with news features
        """
        print("Building news features...")
        
        if df_news.empty:
            print("No news data available")
            return pd.DataFrame()
        
        # Analyze news sentiment and topics
        df_news_analyzed = self.news_analyzer.analyze_news_batch(df_news.reset_index())
        
        # Aggregate daily sentiment
        df_news_features = aggregate_daily_sentiment(df_news_analyzed)
        
        if df_news_features.empty:
            print("No news features generated")
            return pd.DataFrame()
        
        # Set index
        df_news_features = df_news_features.set_index(['date', 'ticker'])
        
        print(f"News features built: {df_news_features.shape}")
        return df_news_features
    
    def build_social_features(self, df_social: pd.DataFrame) -> pd.DataFrame:
        """
        Build social media features from social data.
        
        Args:
            df_social: Social media DataFrame with MultiIndex (date, ticker)
            
        Returns:
            DataFrame with social features
        """
        print("Building social features...")
        
        if df_social.empty:
            print("No social data available")
            return pd.DataFrame()
        
        # Analyze social media sentiment
        df_social_analyzed = self.social_analyzer.analyze_social_batch(df_social.reset_index())
        
        # Aggregate daily sentiment
        df_social_features = aggregate_daily_sentiment(None, df_social_analyzed)
        
        if df_social_features.empty:
            print("No social features generated")
            return pd.DataFrame()
        
        # Set index
        df_social_features = df_social_features.set_index(['date', 'ticker'])
        
        print(f"Social features built: {df_social_features.shape}")
        return df_social_features
    
    def build_macro_features(self, df_px: pd.DataFrame) -> pd.DataFrame:
        """
        Build macroeconomic features.
        
        Args:
            df_px: Price DataFrame for date reference
            
        Returns:
            DataFrame with macro features
        """
        print("Building macro features...")
        
        # Get unique dates
        dates = df_px.index.get_level_values(0).unique()
        tickers = df_px.index.get_level_values(1).unique()
        
        # Create macro features DataFrame
        macro_data = []
        
        for date in dates:
            for ticker in tickers:
                # Placeholder macro features
                # In practice, you'd fetch VIX, rates, etc.
                macro_data.append({
                    'date': date,
                    'ticker': ticker,
                    'vix': np.random.normal(20, 5),  # Placeholder
                    'dgs2': np.random.normal(2.5, 0.5),  # Placeholder
                    'dgs10': np.random.normal(3.0, 0.5),  # Placeholder
                    'dxy': np.random.normal(100, 5),  # Placeholder
                    'earnings_day': 0,  # Placeholder
                    'fomc_week': 0,  # Placeholder
                    'opex_week': 0  # Placeholder
                })
        
        df_macro = pd.DataFrame(macro_data)
        df_macro = df_macro.set_index(['date', 'ticker'])
        
        print(f"Macro features built: {df_macro.shape}")
        return df_macro
    
    def build_calendar_features(self, df_px: pd.DataFrame) -> pd.DataFrame:
        """
        Build calendar-based features.
        
        Args:
            df_px: Price DataFrame for date reference
            
        Returns:
            DataFrame with calendar features
        """
        print("Building calendar features...")
        
        # Get unique dates
        dates = df_px.index.get_level_values(0).unique()
        tickers = df_px.index.get_level_values(1).unique()
        
        # Create calendar features DataFrame
        calendar_data = []
        
        for date in dates:
            for ticker in tickers:
                # Extract calendar features
                date_obj = pd.to_datetime(date)
                
                calendar_data.append({
                    'date': date,
                    'ticker': ticker,
                    'day_of_week': date_obj.dayofweek,
                    'day_of_month': date_obj.day,
                    'month': date_obj.month,
                    'quarter': date_obj.quarter,
                    'year': date_obj.year,
                    'is_month_end': date_obj.is_month_end,
                    'is_quarter_end': date_obj.is_quarter_end,
                    'is_year_end': date_obj.is_year_end,
                    'days_since_earnings': 0,  # Placeholder
                    'days_to_earnings': 0,  # Placeholder
                    'is_earnings_day': 0,  # Placeholder
                    'is_fomc_week': 0,  # Placeholder
                    'is_opex_week': 0  # Placeholder
                })
        
        df_calendar = pd.DataFrame(calendar_data)
        df_calendar = df_calendar.set_index(['date', 'ticker'])
        
        print(f"Calendar features built: {df_calendar.shape}")
        return df_calendar
    
    def build_all_features(self, df_px: pd.DataFrame, 
                          df_news: pd.DataFrame = None,
                          df_social: pd.DataFrame = None) -> pd.DataFrame:
        """
        Build all features for the dataset.
        
        Args:
            df_px: Price DataFrame
            df_news: News DataFrame (optional)
            df_social: Social media DataFrame (optional)
            
        Returns:
            DataFrame with all features
        """
        print("Building comprehensive feature set...")
        
        # Start with technical features
        df_features = self.build_technical_features(df_px)
        
        # Add news features if available
        if df_news is not None and not df_news.empty:
            df_news_features = self.build_news_features(df_news)
            if not df_news_features.empty:
                df_features = df_features.join(df_news_features, how='left')
        
        # Add social features if available
        if df_social is not None and not df_social.empty:
            df_social_features = self.build_social_features(df_social)
            if not df_social_features.empty:
                df_features = df_features.join(df_social_features, how='left')
        
        # Add macro features
        df_macro = self.build_macro_features(df_px)
        df_features = df_features.join(df_macro, how='left')
        
        # Add calendar features
        df_calendar = self.build_calendar_features(df_px)
        df_features = df_features.join(df_calendar, how='left')
        
        # Fill missing values
        df_features = df_features.fillna(0)
        
        print(f"All features built: {df_features.shape}")
        return df_features
    
    def build_targets(self, df_px: pd.DataFrame) -> pd.DataFrame:
        """
        Build target variables.
        
        Args:
            df_px: Price DataFrame
            
        Returns:
            DataFrame with targets
        """
        print("Building targets...")
        
        # Create comprehensive targets
        df_targets = create_comprehensive_targets(df_px)
        
        print(f"Targets built: {df_targets.shape}")
        return df_targets
    
    def build_complete_dataset(self, df_px: pd.DataFrame,
                              df_news: pd.DataFrame = None,
                              df_social: pd.DataFrame = None) -> pd.DataFrame:
        """
        Build complete dataset with features and targets.
        
        Args:
            df_px: Price DataFrame
            df_news: News DataFrame (optional)
            df_social: Social media DataFrame (optional)
            
        Returns:
            Complete dataset DataFrame
        """
        print("Building complete dataset...")
        
        # Build features
        df_features = self.build_all_features(df_px, df_news, df_social)
        
        # Build targets
        df_targets = self.build_targets(df_px)
        
        # Combine features and targets
        df_complete = df_features.join(df_targets, how='inner')
        
        # Remove rows with missing targets
        df_complete = df_complete.dropna(subset=['y_dir', 'y_move'])
        
        print(f"Complete dataset built: {df_complete.shape}")
        return df_complete
    
    def validate_features(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate feature dataset.
        
        Args:
            df: Feature DataFrame
            
        Returns:
            Validation results dictionary
        """
        validation_results = {}
        
        # Basic statistics
        validation_results['shape'] = df.shape
        validation_results['date_range'] = {
            'start': df.index.get_level_values(0).min(),
            'end': df.index.get_level_values(0).max()
        }
        validation_results['tickers'] = df.index.get_level_values(1).nunique()
        
        # Missing values
        missing_counts = df.isnull().sum()
        validation_results['missing_values'] = missing_counts[missing_counts > 0].to_dict()
        
        # Infinite values
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        inf_counts = np.isinf(df[numeric_cols]).sum()
        validation_results['infinite_values'] = inf_counts[inf_counts > 0].to_dict()
        
        # Feature distributions
        feature_stats = {}
        for col in numeric_cols:
            if col in df.columns:
                feature_stats[col] = {
                    'mean': df[col].mean(),
                    'std': df[col].std(),
                    'min': df[col].min(),
                    'max': df[col].max(),
                    'q25': df[col].quantile(0.25),
                    'q75': df[col].quantile(0.75)
                }
        
        validation_results['feature_stats'] = feature_stats
        
        return validation_results
    
    def save_features(self, df: pd.DataFrame, filepath: str):
        """
        Save features to file.
        
        Args:
            df: Features DataFrame
            filepath: Output file path
        """
        if filepath.endswith('.parquet'):
            df.to_parquet(filepath)
        elif filepath.endswith('.csv'):
            df.to_csv(filepath)
        else:
            raise ValueError("Unsupported file format. Use .parquet or .csv")
        
        print(f"Features saved to {filepath}")


def build_features_pipeline(df_px: pd.DataFrame,
                          df_news: pd.DataFrame = None,
                          df_social: pd.DataFrame = None,
                          output_path: str = None,
                          config: Dict[str, Any] = None) -> pd.DataFrame:
    """
    Build features pipeline.
    
    Args:
        df_px: Price DataFrame
        df_news: News DataFrame (optional)
        df_social: Social media DataFrame (optional)
        output_path: Output file path
        config: Configuration dictionary
        
    Returns:
        Complete dataset DataFrame
    """
    # Initialize feature builder
    builder = FeatureBuilder(config)
    
    # Build complete dataset
    df_complete = builder.build_complete_dataset(df_px, df_news, df_social)
    
    # Validate features
    validation_results = builder.validate_features(df_complete)
    print("Feature validation results:")
    print(f"Shape: {validation_results['shape']}")
    print(f"Date range: {validation_results['date_range']}")
    print(f"Tickers: {validation_results['tickers']}")
    print(f"Missing values: {len(validation_results['missing_values'])}")
    print(f"Infinite values: {len(validation_results['infinite_values'])}")
    
    # Save if output path provided
    if output_path:
        builder.save_features(df_complete, output_path)
    
    return df_complete
