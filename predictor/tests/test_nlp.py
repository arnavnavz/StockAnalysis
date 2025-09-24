"""Tests for NLP and sentiment analysis."""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Add src to path
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from src.features.nlp import (
    SimpleSentimentAnalyzer, FinBERTSentimentAnalyzer, NewsAnalyzer,
    SocialMediaAnalyzer, aggregate_daily_sentiment
)


@pytest.fixture
def sample_news_data():
    """Create sample news data for testing."""
    data = [
        {
            'date': '2023-01-01',
            'ticker': 'AAPL',
            'title': 'Apple reports strong quarterly earnings',
            'content': 'Apple Inc. reported better-than-expected quarterly earnings...',
            'url': 'https://example.com/news1',
            'source': 'Reuters'
        },
        {
            'date': '2023-01-01',
            'ticker': 'AAPL',
            'title': 'Apple stock price drops on weak guidance',
            'content': 'Apple shares fell after the company provided disappointing guidance...',
            'url': 'https://example.com/news2',
            'source': 'Bloomberg'
        },
        {
            'date': '2023-01-02',
            'ticker': 'MSFT',
            'title': 'Microsoft announces new AI initiatives',
            'content': 'Microsoft Corp. announced several new artificial intelligence initiatives...',
            'url': 'https://example.com/news3',
            'source': 'Reuters'
        }
    ]
    
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index(['date', 'ticker'])
    return df


@pytest.fixture
def sample_social_data():
    """Create sample social media data for testing."""
    data = [
        {
            'date': '2023-01-01',
            'ticker': 'AAPL',
            'text': 'Apple stock is looking bullish today! #AAPL',
            'platform': 'twitter',
            'user_id': 'user1'
        },
        {
            'date': '2023-01-01',
            'ticker': 'AAPL',
            'text': 'Not impressed with Apple\'s latest earnings report',
            'platform': 'reddit',
            'user_id': 'user2'
        },
        {
            'date': '2023-01-02',
            'ticker': 'MSFT',
            'text': 'Microsoft is killing it with AI! $MSFT',
            'platform': 'twitter',
            'user_id': 'user3'
        }
    ]
    
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index(['date', 'ticker'])
    return df


def test_simple_sentiment_analyzer():
    """Test simple sentiment analyzer."""
    analyzer = SimpleSentimentAnalyzer()
    
    # Test positive sentiment
    positive_text = "This stock is looking great and will definitely go up!"
    sentiment = analyzer.analyze(positive_text)
    assert sentiment > 0
    
    # Test negative sentiment
    negative_text = "This stock is terrible and will definitely go down!"
    sentiment = analyzer.analyze(negative_text)
    assert sentiment < 0
    
    # Test neutral sentiment
    neutral_text = "The stock price is unchanged today."
    sentiment = analyzer.analyze(neutral_text)
    assert sentiment == 0
    
    # Test empty text
    empty_text = ""
    sentiment = analyzer.analyze(empty_text)
    assert sentiment == 0
    
    # Test None
    sentiment = analyzer.analyze(None)
    assert sentiment == 0


def test_news_analyzer():
    """Test news analyzer."""
    analyzer = NewsAnalyzer()
    
    # Test article analysis
    title = "Apple reports strong quarterly earnings"
    content = "Apple Inc. reported better-than-expected quarterly earnings..."
    
    analysis = analyzer.analyze_article(title, content)
    
    # Check that analysis contains expected keys
    assert 'sentiment' in analysis
    assert 'topics' in analysis
    assert 'text_length' in analysis
    assert 'word_count' in analysis
    
    # Check that sentiment is a float
    assert isinstance(analysis['sentiment'], float)
    assert -1 <= analysis['sentiment'] <= 1
    
    # Check that topics is a dictionary
    assert isinstance(analysis['topics'], dict)
    
    # Check that text length and word count are positive
    assert analysis['text_length'] > 0
    assert analysis['word_count'] > 0


def test_news_analyzer_batch(sample_news_data):
    """Test news analyzer batch processing."""
    analyzer = NewsAnalyzer()
    
    df_analyzed = analyzer.analyze_news_batch(sample_news_data.reset_index())
    
    # Check that all expected columns are present
    expected_cols = ['date', 'ticker', 'sentiment', 'text_length', 'word_count']
    for col in expected_cols:
        assert col in df_analyzed.columns
    
    # Check that sentiment values are in valid range
    assert all(-1 <= val <= 1 for val in df_analyzed['sentiment'])
    
    # Check that text length and word count are positive
    assert all(val > 0 for val in df_analyzed['text_length'])
    assert all(val > 0 for val in df_analyzed['word_count'])


def test_social_media_analyzer():
    """Test social media analyzer."""
    analyzer = SocialMediaAnalyzer()
    
    # Test post analysis
    text = "This stock is looking bullish today! #AAPL"
    analysis = analyzer.analyze_post(text, platform='twitter')
    
    # Check that analysis contains expected keys
    assert 'sentiment' in analysis
    assert 'mention_count' in analysis
    assert 'hashtag_count' in analysis
    assert 'exclamation_count' in analysis
    assert 'caps_ratio' in analysis
    
    # Check that sentiment is a float
    assert isinstance(analysis['sentiment'], float)
    assert -1 <= analysis['sentiment'] <= 1
    
    # Check that counts are non-negative integers
    assert analysis['mention_count'] >= 0
    assert analysis['hashtag_count'] >= 0
    assert analysis['exclamation_count'] >= 0
    
    # Check that caps ratio is between 0 and 1
    assert 0 <= analysis['caps_ratio'] <= 1


def test_social_media_analyzer_batch(sample_social_data):
    """Test social media analyzer batch processing."""
    analyzer = SocialMediaAnalyzer()
    
    df_analyzed = analyzer.analyze_social_batch(sample_social_data.reset_index())
    
    # Check that all expected columns are present
    expected_cols = ['date', 'ticker', 'platform', 'user_id', 'sentiment', 
                   'mention_count', 'hashtag_count', 'exclamation_count', 'caps_ratio']
    for col in expected_cols:
        assert col in df_analyzed.columns
    
    # Check that sentiment values are in valid range
    assert all(-1 <= val <= 1 for val in df_analyzed['sentiment'])
    
    # Check that counts are non-negative
    assert all(val >= 0 for val in df_analyzed['mention_count'])
    assert all(val >= 0 for val in df_analyzed['hashtag_count'])
    assert all(val >= 0 for val in df_analyzed['exclamation_count'])
    
    # Check that caps ratio is between 0 and 1
    assert all(0 <= val <= 1 for val in df_analyzed['caps_ratio'])


def test_aggregate_daily_sentiment(sample_news_data, sample_social_data):
    """Test daily sentiment aggregation."""
    # Test with news data only
    df_news_analyzed = pd.DataFrame([
        {'date': '2023-01-01', 'ticker': 'AAPL', 'sentiment': 0.5, 'text_length': 100},
        {'date': '2023-01-01', 'ticker': 'AAPL', 'sentiment': -0.3, 'text_length': 80},
        {'date': '2023-01-02', 'ticker': 'MSFT', 'sentiment': 0.7, 'text_length': 120}
    ])
    
    df_aggregated = aggregate_daily_sentiment(df_news_analyzed)
    
    # Check that aggregation worked
    assert not df_aggregated.empty
    assert 'date' in df_aggregated.columns
    assert 'ticker' in df_aggregated.columns
    
    # Check that sentiment statistics are present
    sentiment_cols = [col for col in df_aggregated.columns if 'sentiment' in col]
    assert len(sentiment_cols) > 0


def test_sentiment_analyzer_edge_cases():
    """Test sentiment analyzer with edge cases."""
    analyzer = SimpleSentimentAnalyzer()
    
    # Test with very long text
    long_text = "This is a very long text. " * 1000
    sentiment = analyzer.analyze(long_text)
    assert isinstance(sentiment, float)
    assert -1 <= sentiment <= 1
    
    # Test with special characters
    special_text = "!!!@@@###$$$%%%^^^&&&***"
    sentiment = analyzer.analyze(special_text)
    assert isinstance(sentiment, float)
    assert -1 <= sentiment <= 1
    
    # Test with numbers only
    numbers_text = "123456789"
    sentiment = analyzer.analyze(numbers_text)
    assert isinstance(sentiment, float)
    assert -1 <= sentiment <= 1


def test_news_analyzer_topic_extraction():
    """Test news analyzer topic extraction."""
    analyzer = NewsAnalyzer()
    
    # Test earnings topic
    title = "Apple reports quarterly earnings"
    content = "The company reported strong quarterly earnings..."
    analysis = analyzer.analyze_article(title, content)
    assert analysis['topics']['earnings'] == True
    
    # Test guidance topic
    title = "Company provides guidance for next quarter"
    content = "The management provided guidance for the next quarter..."
    analysis = analyzer.analyze_article(title, content)
    assert analysis['topics']['guidance'] == True
    
    # Test merger topic
    title = "Company announces merger with competitor"
    content = "The company announced a merger with its main competitor..."
    analysis = analyzer.analyze_article(title, content)
    assert analysis['topics']['merger'] == True


def test_social_media_analyzer_features():
    """Test social media analyzer feature extraction."""
    analyzer = SocialMediaAnalyzer()
    
    # Test mention extraction
    text = "Hey @user1 and @user2, what do you think about $AAPL?"
    analysis = analyzer.analyze_post(text)
    assert analysis['mention_count'] == 2
    
    # Test hashtag extraction
    text = "Great day for #stocks #investing #trading"
    analysis = analyzer.analyze_post(text)
    assert analysis['hashtag_count'] == 3
    
    # Test exclamation extraction
    text = "Wow! This is amazing! Incredible!"
    analysis = analyzer.analyze_post(text)
    assert analysis['exclamation_count'] == 3
    
    # Test caps ratio
    text = "THIS IS ALL CAPS"
    analysis = analyzer.analyze_post(text)
    assert analysis['caps_ratio'] == 1.0
    
    text = "this is all lowercase"
    analysis = analyzer.analyze_post(text)
    assert analysis['caps_ratio'] == 0.0


def test_nlp_performance():
    """Test NLP processing performance."""
    import time
    
    analyzer = SimpleSentimentAnalyzer()
    
    # Test with multiple texts
    texts = ["This is a test text. " * 100] * 1000
    
    start_time = time.time()
    sentiments = [analyzer.analyze(text) for text in texts]
    end_time = time.time()
    
    # Check that processing is reasonably fast
    assert end_time - start_time < 5.0, "NLP processing is too slow"
    
    # Check that all sentiments are valid
    assert all(isinstance(s, float) for s in sentiments)
    assert all(-1 <= s <= 1 for s in sentiments)
