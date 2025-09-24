"""NLP and sentiment analysis for news and social media data."""

import re
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Union
import warnings
from datetime import datetime, timedelta

# Try to import transformers, fall back to simple sentiment if not available
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    warnings.warn("Transformers not available. Using simple sentiment analysis.")

# Try to import sentence transformers
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class SimpleSentimentAnalyzer:
    """Simple rule-based sentiment analyzer as fallback."""
    
    def __init__(self):
        self.positive_words = {
            'positive', 'bullish', 'up', 'rise', 'gain', 'profit', 'beat', 'exceed',
            'strong', 'growth', 'increase', 'surge', 'rally', 'outperform', 'upgrade',
            'buy', 'outperform', 'strong', 'solid', 'robust', 'excellent', 'great'
        }
        
        self.negative_words = {
            'negative', 'bearish', 'down', 'fall', 'loss', 'miss', 'disappoint',
            'weak', 'decline', 'decrease', 'drop', 'crash', 'underperform', 'downgrade',
            'sell', 'underperform', 'weak', 'poor', 'terrible', 'awful', 'bad'
        }
    
    def analyze(self, text: str) -> float:
        """Analyze sentiment of text."""
        if not text or pd.isna(text):
            return 0.0
        
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        
        if not words:
            return 0.0
        
        positive_count = sum(1 for word in words if word in self.positive_words)
        negative_count = sum(1 for word in words if word in self.negative_words)
        
        total_sentiment_words = positive_count + negative_count
        if total_sentiment_words == 0:
            return 0.0
        
        sentiment = (positive_count - negative_count) / total_sentiment_words
        return np.clip(sentiment, -1.0, 1.0)


class FinBERTSentimentAnalyzer:
    """FinBERT-based sentiment analyzer."""
    
    def __init__(self, model_name: str = "ProsusAI/finbert"):
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("Transformers library not available")
        
        self.model_name = model_name
        self.pipeline = None
        self._load_model()
    
    def _load_model(self):
        """Load the FinBERT model."""
        try:
            self.pipeline = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                tokenizer=self.model_name,
                return_all_scores=True
            )
        except Exception as e:
            print(f"Failed to load FinBERT: {e}")
            print("Falling back to simple sentiment analyzer")
            self.pipeline = None
    
    def analyze(self, text: str) -> float:
        """Analyze sentiment of text using FinBERT."""
        if not text or pd.isna(text):
            return 0.0
        
        if self.pipeline is None:
            # Fallback to simple analyzer
            simple_analyzer = SimpleSentimentAnalyzer()
            return simple_analyzer.analyze(text)
        
        try:
            # Truncate text if too long
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
            
            results = self.pipeline(text)
            
            # Extract sentiment scores
            for result in results:
                if result['label'] == 'LABEL_0':  # Negative
                    return -result['score']
                elif result['label'] == 'LABEL_1':  # Positive
                    return result['score']
            
            return 0.0
            
        except Exception as e:
            print(f"Error in FinBERT analysis: {e}")
            # Fallback to simple analyzer
            simple_analyzer = SimpleSentimentAnalyzer()
            return simple_analyzer.analyze(text)


class NewsAnalyzer:
    """Analyze news articles for sentiment and topics."""
    
    def __init__(self, model_name: str = "ProsusAI/finbert"):
        self.sentiment_analyzer = FinBERTSentimentAnalyzer(model_name)
        self.topic_keywords = {
            "earnings": ["earnings", "quarterly", "q1", "q2", "q3", "q4", "eps", "revenue"],
            "guidance": ["guidance", "outlook", "forecast", "expects", "projected", "target"],
            "merger": ["merger", "acquisition", "takeover", "deal", "buyout", "consolidation"],
            "litigation": ["lawsuit", "settlement", "court", "legal", "litigation", "sue"],
            "analyst": ["upgrade", "downgrade", "rating", "target price", "analyst", "initiate"],
            "dividend": ["dividend", "yield", "payout", "distribution"],
            "stock_split": ["split", "reverse split", "stock split"],
            "insider": ["insider", "executive", "ceo", "cfo", "director", "officer"]
        }
    
    def extract_topics(self, text: str) -> Dict[str, bool]:
        """Extract topic flags from text."""
        if not text or pd.isna(text):
            return {topic: False for topic in self.topic_keywords.keys()}
        
        text_lower = text.lower()
        topics = {}
        
        for topic, keywords in self.topic_keywords.items():
            topics[topic] = any(keyword in text_lower for keyword in keywords)
        
        return topics
    
    def analyze_article(self, title: str, content: str = None) -> Dict:
        """Analyze a single article."""
        # Combine title and content
        full_text = title
        if content and not pd.isna(content):
            full_text += " " + str(content)
        
        # Analyze sentiment
        sentiment = self.sentiment_analyzer.analyze(full_text)
        
        # Extract topics
        topics = self.extract_topics(full_text)
        
        return {
            "sentiment": sentiment,
            "topics": topics,
            "text_length": len(full_text),
            "word_count": len(full_text.split())
        }
    
    def analyze_news_batch(self, df_news: pd.DataFrame) -> pd.DataFrame:
        """Analyze a batch of news articles."""
        results = []
        
        for idx, row in df_news.iterrows():
            analysis = self.analyze_article(
                title=row.get('title', ''),
                content=row.get('content', '')
            )
            
            result = {
                'date': row.get('date'),
                'ticker': row.get('ticker'),
                'sentiment': analysis['sentiment'],
                'text_length': analysis['text_length'],
                'word_count': analysis['word_count']
            }
            
            # Add topic flags
            for topic, flag in analysis['topics'].items():
                result[f'topic_{topic}'] = flag
            
            results.append(result)
        
        return pd.DataFrame(results)


class SocialMediaAnalyzer:
    """Analyze social media posts for sentiment and mentions."""
    
    def __init__(self):
        self.sentiment_analyzer = SimpleSentimentAnalyzer()  # Use simple for social media
    
    def analyze_post(self, text: str, platform: str = "twitter") -> Dict:
        """Analyze a single social media post."""
        if not text or pd.isna(text):
            return {
                "sentiment": 0.0,
                "mention_count": 0,
                "hashtag_count": 0,
                "exclamation_count": 0,
                "caps_ratio": 0.0
            }
        
        # Basic sentiment
        sentiment = self.sentiment_analyzer.analyze(text)
        
        # Extract features
        mention_count = len(re.findall(r'@\w+', text))
        hashtag_count = len(re.findall(r'#\w+', text))
        exclamation_count = text.count('!')
        caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
        
        return {
            "sentiment": sentiment,
            "mention_count": mention_count,
            "hashtag_count": hashtag_count,
            "exclamation_count": exclamation_count,
            "caps_ratio": caps_ratio
        }
    
    def analyze_social_batch(self, df_social: pd.DataFrame) -> pd.DataFrame:
        """Analyze a batch of social media posts."""
        results = []
        
        for idx, row in df_social.iterrows():
            analysis = self.analyze_post(
                text=row.get('text', ''),
                platform=row.get('platform', 'twitter')
            )
            
            result = {
                'date': row.get('date'),
                'ticker': row.get('ticker'),
                'platform': row.get('platform'),
                'user_id': row.get('user_id'),
                **analysis
            }
            
            results.append(result)
        
        return pd.DataFrame(results)


def aggregate_daily_sentiment(df_news: pd.DataFrame, df_social: pd.DataFrame = None) -> pd.DataFrame:
    """
    Aggregate daily sentiment from news and social media.
    
    Args:
        df_news: News DataFrame with sentiment analysis
        df_social: Social media DataFrame with sentiment analysis
        
    Returns:
        Aggregated daily sentiment DataFrame
    """
    results = []
    
    # Aggregate news sentiment
    if df_news is not None and not df_news.empty:
        news_agg = df_news.groupby(['date', 'ticker']).agg({
            'sentiment': ['mean', 'median', 'std', 'count'],
            'text_length': 'mean',
            'word_count': 'mean'
        }).reset_index()
        
        # Flatten column names
        news_agg.columns = ['date', 'ticker'] + [
            f'news_{col[1]}' if col[1] else col[0] 
            for col in news_agg.columns[2:]
        ]
        
        # Add topic aggregations
        topic_cols = [col for col in df_news.columns if col.startswith('topic_')]
        if topic_cols:
            topic_agg = df_news.groupby(['date', 'ticker'])[topic_cols].sum().reset_index()
            news_agg = news_agg.merge(topic_agg, on=['date', 'ticker'], how='left')
        
        results.append(news_agg)
    
    # Aggregate social sentiment
    if df_social is not None and not df_social.empty:
        social_agg = df_social.groupby(['date', 'ticker']).agg({
            'sentiment': ['mean', 'median', 'std', 'count'],
            'mention_count': 'sum',
            'hashtag_count': 'sum',
            'exclamation_count': 'sum',
            'caps_ratio': 'mean'
        }).reset_index()
        
        # Flatten column names
        social_agg.columns = ['date', 'ticker'] + [
            f'social_{col[1]}' if col[1] else col[0] 
            for col in social_agg.columns[2:]
        ]
        
        results.append(social_agg)
    
    # Combine results
    if results:
        final_df = results[0]
        for df in results[1:]:
            final_df = final_df.merge(df, on=['date', 'ticker'], how='outer')
        
        return final_df
    else:
        return pd.DataFrame()


def calculate_sentiment_momentum(df_sentiment: pd.DataFrame, windows: List[int] = [3, 7, 14]) -> pd.DataFrame:
    """
    Calculate sentiment momentum over different windows.
    
    Args:
        df_sentiment: Daily sentiment DataFrame
        windows: List of window periods
        
    Returns:
        DataFrame with sentiment momentum features
    """
    out = df_sentiment.copy()
    
    sentiment_cols = [col for col in df_sentiment.columns if 'sentiment' in col]
    
    for col in sentiment_cols:
        for window in windows:
            # Rolling mean
            out[f'{col}_ma_{window}'] = out.groupby('ticker')[col].rolling(window).mean().reset_index(0, drop=True)
            
            # Rolling std
            out[f'{col}_std_{window}'] = out.groupby('ticker')[col].rolling(window).std().reset_index(0, drop=True)
            
            # Momentum (current vs past)
            out[f'{col}_momentum_{window}'] = out[col] - out.groupby('ticker')[col].shift(window)
    
    return out


def detect_sentiment_anomalies(df_sentiment: pd.DataFrame, threshold: float = 2.0) -> pd.DataFrame:
    """
    Detect sentiment anomalies using z-score.
    
    Args:
        df_sentiment: Daily sentiment DataFrame
        threshold: Z-score threshold for anomaly detection
        
    Returns:
        DataFrame with anomaly flags
    """
    out = df_sentiment.copy()
    
    sentiment_cols = [col for col in df_sentiment.columns if 'sentiment' in col]
    
    for col in sentiment_cols:
        # Calculate rolling z-score
        rolling_mean = out.groupby('ticker')[col].rolling(20).mean().reset_index(0, drop=True)
        rolling_std = out.groupby('ticker')[col].rolling(20).std().reset_index(0, drop=True)
        
        z_score = (out[col] - rolling_mean) / rolling_std
        out[f'{col}_anomaly'] = (z_score.abs() > threshold).astype(int)
    
    return out
