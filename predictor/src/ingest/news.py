"""News data ingestion from various sources."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import requests
from datetime import datetime, timedelta
import time
import warnings
from bs4 import BeautifulSoup
import feedparser

warnings.filterwarnings("ignore", category=UserWarning)


class NewsDataIngester:
    """News data ingestion from multiple sources."""
    
    def __init__(self, polygon_api_key: str = None, finnhub_api_key: str = None):
        """
        Initialize news data ingester.
        
        Args:
            polygon_api_key: Polygon API key
            finnhub_api_key: Finnhub API key
        """
        self.polygon_api_key = polygon_api_key
        self.finnhub_api_key = finnhub_api_key
        self.polygon_base_url = "https://api.polygon.io"
        self.finnhub_base_url = "https://finnhub.io/api/v1"
        
    def get_polygon_news(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Get news data from Polygon API.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with news data
        """
        if not self.polygon_api_key:
            raise ValueError("Polygon API key not provided")
        
        url = f"{self.polygon_base_url}/v2/reference/news"
        params = {
            'ticker': ticker,
            'published_utc.gte': start_date,
            'published_utc.lte': end_date,
            'limit': 1000,
            'apikey': self.polygon_api_key
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if 'results' not in data:
                return pd.DataFrame()
            
            # Convert to DataFrame
            df = pd.DataFrame(data['results'])
            
            # Parse and clean data
            df['date'] = pd.to_datetime(df['published_utc'])
            df['ticker'] = ticker
            df['title'] = df['title'].fillna('')
            df['content'] = df['content'].fillna('')
            df['url'] = df['url'].fillna('')
            df['source'] = df['publisher'].fillna('')
            
            # Select relevant columns
            df = df[['date', 'ticker', 'title', 'content', 'url', 'source']]
            
            return df
            
        except Exception as e:
            print(f"Error fetching Polygon news for {ticker}: {e}")
            return pd.DataFrame()
    
    def get_finnhub_news(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Get news data from Finnhub API.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with news data
        """
        if not self.finnhub_api_key:
            raise ValueError("Finnhub API key not provided")
        
        url = f"{self.finnhub_base_url}/company-news"
        params = {
            'symbol': ticker,
            'from': start_date,
            'to': end_date,
            'token': self.finnhub_api_key
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                return pd.DataFrame()
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            df['date'] = pd.to_datetime(df['datetime'], unit='s')
            df['ticker'] = ticker
            df['title'] = df['headline'].fillna('')
            df['content'] = df['summary'].fillna('')
            df['url'] = df['url'].fillna('')
            df['source'] = df['source'].fillna('')
            
            # Select relevant columns
            df = df[['date', 'ticker', 'title', 'content', 'url', 'source']]
            
            return df
            
        except Exception as e:
            print(f"Error fetching Finnhub news for {ticker}: {e}")
            return pd.DataFrame()
    
    def get_rss_news(self, rss_urls: List[str], ticker: str = None) -> pd.DataFrame:
        """
        Get news data from RSS feeds.
        
        Args:
            rss_urls: List of RSS feed URLs
            ticker: Stock ticker symbol (optional)
            
        Returns:
            DataFrame with news data
        """
        all_news = []
        
        for rss_url in rss_urls:
            try:
                feed = feedparser.parse(rss_url)
                
                for entry in feed.entries:
                    # Extract data
                    title = entry.get('title', '')
                    content = entry.get('summary', '')
                    url = entry.get('link', '')
                    source = entry.get('source', {}).get('title', '')
                    
                    # Parse date
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        date = datetime(*entry.published_parsed[:6])
                    else:
                        date = datetime.now()
                    
                    all_news.append({
                        'date': date,
                        'ticker': ticker,
                        'title': title,
                        'content': content,
                        'url': url,
                        'source': source
                    })
                    
            except Exception as e:
                print(f"Error parsing RSS feed {rss_url}: {e}")
                continue
        
        if all_news:
            return pd.DataFrame(all_news)
        else:
            return pd.DataFrame()
    
    def get_news_data(self, ticker: str, start_date: str, end_date: str,
                     source: str = 'auto') -> pd.DataFrame:
        """
        Get news data from specified source.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            source: Data source ('polygon', 'finnhub', 'rss', 'auto')
            
        Returns:
            DataFrame with news data
        """
        if source == 'auto':
            # Try sources in order of preference
            sources = ['polygon', 'finnhub']
        else:
            sources = [source]
        
        for src in sources:
            try:
                if src == 'polygon' and self.polygon_api_key:
                    df = self.get_polygon_news(ticker, start_date, end_date)
                elif src == 'finnhub' and self.finnhub_api_key:
                    df = self.get_finnhub_news(ticker, start_date, end_date)
                else:
                    continue
                
                if not df.empty:
                    print(f"Successfully fetched news for {ticker} from {src}")
                    return df
                    
            except Exception as e:
                print(f"Error with {src} for {ticker}: {e}")
                continue
        
        print(f"Failed to fetch news for {ticker} from any source")
        return pd.DataFrame()
    
    def get_multiple_tickers_news(self, tickers: List[str], start_date: str, end_date: str,
                                 source: str = 'auto', delay: float = 0.1) -> pd.DataFrame:
        """
        Get news data for multiple tickers.
        
        Args:
            tickers: List of ticker symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            source: Data source
            delay: Delay between requests (seconds)
            
        Returns:
            Combined DataFrame with all ticker news data
        """
        all_news = []
        
        for i, ticker in enumerate(tickers):
            print(f"Fetching news for {ticker} ({i+1}/{len(tickers)})")
            
            df = self.get_news_data(ticker, start_date, end_date, source)
            if not df.empty:
                all_news.append(df)
            
            # Add delay to avoid rate limiting
            if delay > 0 and i < len(tickers) - 1:
                time.sleep(delay)
        
        if all_news:
            combined_df = pd.concat(all_news, ignore_index=True)
            return combined_df
        else:
            return pd.DataFrame()
    
    def clean_news_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and validate news data.
        
        Args:
            df: Raw news DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        if df.empty:
            return df
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['date', 'ticker', 'title'])
        
        # Sort by date and ticker
        df = df.sort_values(['ticker', 'date'])
        
        # Remove rows with missing critical data
        df = df.dropna(subset=['title'])
        
        # Clean text data
        df['title'] = df['title'].str.strip()
        df['content'] = df['content'].str.strip()
        df['source'] = df['source'].str.strip()
        
        # Remove empty titles
        df = df[df['title'] != '']
        
        # Remove very short titles (likely noise)
        df = df[df['title'].str.len() > 10]
        
        # Set date as index
        df = df.set_index(['date', 'ticker'])
        
        return df
    
    def save_news_data(self, df: pd.DataFrame, filepath: str):
        """
        Save news data to file.
        
        Args:
            df: News DataFrame
            filepath: Output file path
        """
        if filepath.endswith('.parquet'):
            df.to_parquet(filepath)
        elif filepath.endswith('.csv'):
            df.to_csv(filepath)
        else:
            raise ValueError("Unsupported file format. Use .parquet or .csv")
        
        print(f"News data saved to {filepath}")


def get_financial_rss_feeds() -> List[str]:
    """
    Get list of financial RSS feeds.
    
    Returns:
        List of RSS feed URLs
    """
    return [
        'https://feeds.finance.yahoo.com/rss/2.0/headline',
        'https://feeds.marketwatch.com/marketwatch/marketpulse/',
        'https://feeds.bloomberg.com/markets/news.rss',
        'https://feeds.reuters.com/news/wealth',
        'https://feeds.cnn.com/rss/edition.rss',
        'https://feeds.nbcnews.com/nbcnews/public/news',
        'https://feeds.abcnews.com/abcnews/topstories',
        'https://feeds.foxnews.com/foxnews/latest',
        'https://feeds.cbsnews.com/CBSNewsMain',
        'https://feeds.npr.org/1001/rss.xml'
    ]


def ingest_financial_news(start_date: str, end_date: str,
                         tickers: List[str] = None,
                         output_path: str = None,
                         polygon_api_key: str = None,
                         finnhub_api_key: str = None) -> pd.DataFrame:
    """
    Ingest financial news data.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        tickers: List of ticker symbols
        output_path: Output file path
        polygon_api_key: Polygon API key
        finnhub_api_key: Finnhub API key
        
    Returns:
        DataFrame with financial news data
    """
    # Initialize ingester
    ingester = NewsDataIngester(polygon_api_key, finnhub_api_key)
    
    # Get tickers if not provided
    if tickers is None:
        tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA']
    
    print(f"Fetching news for {len(tickers)} tickers")
    
    # Get news data
    df = ingester.get_multiple_tickers_news(tickers, start_date, end_date)
    
    # Clean data
    df = ingester.clean_news_data(df)
    
    # Save if output path provided
    if output_path:
        ingester.save_news_data(df, output_path)
    
    return df


def ingest_rss_news(rss_urls: List[str] = None,
                   output_path: str = None) -> pd.DataFrame:
    """
    Ingest news data from RSS feeds.
    
    Args:
        rss_urls: List of RSS feed URLs
        output_path: Output file path
        
    Returns:
        DataFrame with RSS news data
    """
    # Initialize ingester
    ingester = NewsDataIngester()
    
    # Get RSS URLs if not provided
    if rss_urls is None:
        rss_urls = get_financial_rss_feeds()
    
    print(f"Fetching news from {len(rss_urls)} RSS feeds")
    
    # Get news data
    df = ingester.get_rss_news(rss_urls)
    
    # Clean data
    df = ingester.clean_news_data(df)
    
    # Save if output path provided
    if output_path:
        ingester.save_news_data(df, output_path)
    
    return df
