"""Price data ingestion from various sources."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import requests
import yfinance as yf
from datetime import datetime, timedelta
import time
import warnings

warnings.filterwarnings("ignore", category=UserWarning)


class PriceDataIngester:
    """Price data ingestion from multiple sources."""
    
    def __init__(self, polygon_api_key: str = None, finnhub_api_key: str = None):
        """
        Initialize price data ingester.
        
        Args:
            polygon_api_key: Polygon API key
            finnhub_api_key: Finnhub API key
        """
        self.polygon_api_key = polygon_api_key
        self.finnhub_api_key = finnhub_api_key
        self.polygon_base_url = "https://api.polygon.io"
        self.finnhub_base_url = "https://finnhub.io/api/v1"
        
    def get_polygon_data(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Get price data from Polygon API.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with price data
        """
        if not self.polygon_api_key:
            raise ValueError("Polygon API key not provided")
        
        url = f"{self.polygon_base_url}/v2/aggs/ticker/{ticker}/range/1/day/{start_date}/{end_date}"
        params = {
            'adjusted': 'true',
            'sort': 'asc',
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
            df['date'] = pd.to_datetime(df['t'], unit='ms')
            df['ticker'] = ticker
            
            # Rename columns
            df = df.rename(columns={
                'o': 'open',
                'h': 'high',
                'l': 'low',
                'c': 'close',
                'v': 'volume',
                'vw': 'volume_weighted_price'
            })
            
            # Select relevant columns
            df = df[['date', 'ticker', 'open', 'high', 'low', 'close', 'volume']]
            
            return df
            
        except Exception as e:
            print(f"Error fetching Polygon data for {ticker}: {e}")
            return pd.DataFrame()
    
    def get_finnhub_data(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Get price data from Finnhub API.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with price data
        """
        if not self.finnhub_api_key:
            raise ValueError("Finnhub API key not provided")
        
        # Convert dates to timestamps
        start_ts = int(pd.to_datetime(start_date).timestamp())
        end_ts = int(pd.to_datetime(end_date).timestamp())
        
        url = f"{self.finnhub_base_url}/stock/candle"
        params = {
            'symbol': ticker,
            'resolution': 'D',
            'from': start_ts,
            'to': end_ts,
            'token': self.finnhub_api_key
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data['s'] != 'ok':
                return pd.DataFrame()
            
            # Convert to DataFrame
            df = pd.DataFrame({
                'date': pd.to_datetime(data['t'], unit='s'),
                'ticker': ticker,
                'open': data['o'],
                'high': data['h'],
                'low': data['l'],
                'close': data['c'],
                'volume': data['v']
            })
            
            return df
            
        except Exception as e:
            print(f"Error fetching Finnhub data for {ticker}: {e}")
            return pd.DataFrame()
    
    def get_yahoo_data(self, ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        Get price data from Yahoo Finance.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with price data
        """
        try:
            # Download data using yfinance
            stock = yf.Ticker(ticker)
            df = stock.history(start=start_date, end=end_date)
            
            if df.empty:
                return pd.DataFrame()
            
            # Reset index to get date as column
            df = df.reset_index()
            df['ticker'] = ticker
            
            # Rename columns
            df = df.rename(columns={
                'Date': 'date',
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            })
            
            # Select relevant columns
            df = df[['date', 'ticker', 'open', 'high', 'low', 'close', 'volume']]
            
            return df
            
        except Exception as e:
            print(f"Error fetching Yahoo data for {ticker}: {e}")
            return pd.DataFrame()
    
    def get_price_data(self, ticker: str, start_date: str, end_date: str, 
                      source: str = 'auto') -> pd.DataFrame:
        """
        Get price data from specified source.
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            source: Data source ('polygon', 'finnhub', 'yahoo', 'auto')
            
        Returns:
            DataFrame with price data
        """
        if source == 'auto':
            # Try sources in order of preference
            sources = ['polygon', 'finnhub', 'yahoo']
        else:
            sources = [source]
        
        for src in sources:
            try:
                if src == 'polygon' and self.polygon_api_key:
                    df = self.get_polygon_data(ticker, start_date, end_date)
                elif src == 'finnhub' and self.finnhub_api_key:
                    df = self.get_finnhub_data(ticker, start_date, end_date)
                elif src == 'yahoo':
                    df = self.get_yahoo_data(ticker, start_date, end_date)
                else:
                    continue
                
                if not df.empty:
                    print(f"Successfully fetched data for {ticker} from {src}")
                    return df
                    
            except Exception as e:
                print(f"Error with {src} for {ticker}: {e}")
                continue
        
        print(f"Failed to fetch data for {ticker} from any source")
        return pd.DataFrame()
    
    def get_multiple_tickers(self, tickers: List[str], start_date: str, end_date: str,
                           source: str = 'auto', delay: float = 0.1) -> pd.DataFrame:
        """
        Get price data for multiple tickers.
        
        Args:
            tickers: List of ticker symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            source: Data source
            delay: Delay between requests (seconds)
            
        Returns:
            Combined DataFrame with all ticker data
        """
        all_data = []
        
        for i, ticker in enumerate(tickers):
            print(f"Fetching data for {ticker} ({i+1}/{len(tickers)})")
            
            df = self.get_price_data(ticker, start_date, end_date, source)
            if not df.empty:
                all_data.append(df)
            
            # Add delay to avoid rate limiting
            if delay > 0 and i < len(tickers) - 1:
                time.sleep(delay)
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            return combined_df
        else:
            return pd.DataFrame()
    
    def get_sp500_tickers(self) -> List[str]:
        """
        Get S&P 500 ticker list.
        
        Returns:
            List of S&P 500 ticker symbols
        """
        try:
            # Use Wikipedia S&P 500 list
            url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
            tables = pd.read_html(url)
            sp500_table = tables[0]
            tickers = sp500_table['Symbol'].tolist()
            return tickers
        except Exception as e:
            print(f"Error fetching S&P 500 list: {e}")
            # Fallback to a small subset
            return ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'BRK.B', 'UNH', 'JNJ']
    
    def get_nasdaq100_tickers(self) -> List[str]:
        """
        Get NASDAQ 100 ticker list.
        
        Returns:
            List of NASDAQ 100 ticker symbols
        """
        try:
            # Use Wikipedia NASDAQ 100 list
            url = "https://en.wikipedia.org/wiki/Nasdaq-100"
            tables = pd.read_html(url)
            nasdaq_table = tables[4]  # The table with tickers
            tickers = nasdaq_table['Ticker'].tolist()
            return tickers
        except Exception as e:
            print(f"Error fetching NASDAQ 100 list: {e}")
            # Fallback to a small subset
            return ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'ADBE', 'NFLX', 'PYPL']
    
    def clean_price_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and validate price data.
        
        Args:
            df: Raw price DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        if df.empty:
            return df
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['date', 'ticker'])
        
        # Sort by date and ticker
        df = df.sort_values(['ticker', 'date'])
        
        # Remove rows with missing critical data
        df = df.dropna(subset=['open', 'high', 'low', 'close'])
        
        # Validate price data
        df = df[df['open'] > 0]
        df = df[df['high'] > 0]
        df = df[df['low'] > 0]
        df = df[df['close'] > 0]
        df = df[df['volume'] >= 0]
        
        # Validate OHLC relationships
        df = df[df['high'] >= df['low']]
        df = df[df['high'] >= df['open']]
        df = df[df['high'] >= df['close']]
        df = df[df['low'] <= df['open']]
        df = df[df['low'] <= df['close']]
        
        # Fill missing volume with 0
        df['volume'] = df['volume'].fillna(0)
        
        # Set date as index
        df = df.set_index(['date', 'ticker'])
        
        return df
    
    def save_price_data(self, df: pd.DataFrame, filepath: str):
        """
        Save price data to file.
        
        Args:
            df: Price DataFrame
            filepath: Output file path
        """
        if filepath.endswith('.parquet'):
            df.to_parquet(filepath)
        elif filepath.endswith('.csv'):
            df.to_csv(filepath)
        else:
            raise ValueError("Unsupported file format. Use .parquet or .csv")
        
        print(f"Price data saved to {filepath}")


def ingest_sp500_data(start_date: str, end_date: str, 
                     output_path: str = None,
                     polygon_api_key: str = None,
                     finnhub_api_key: str = None) -> pd.DataFrame:
    """
    Ingest S&P 500 price data.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        output_path: Output file path
        polygon_api_key: Polygon API key
        finnhub_api_key: Finnhub API key
        
    Returns:
        DataFrame with S&P 500 price data
    """
    # Initialize ingester
    ingester = PriceDataIngester(polygon_api_key, finnhub_api_key)
    
    # Get S&P 500 tickers
    tickers = ingester.get_sp500_tickers()
    print(f"Found {len(tickers)} S&P 500 tickers")
    
    # Get price data
    df = ingester.get_multiple_tickers(tickers, start_date, end_date)
    
    # Clean data
    df = ingester.clean_price_data(df)
    
    # Save if output path provided
    if output_path:
        ingester.save_price_data(df, output_path)
    
    return df


def ingest_nasdaq100_data(start_date: str, end_date: str,
                         output_path: str = None,
                         polygon_api_key: str = None,
                         finnhub_api_key: str = None) -> pd.DataFrame:
    """
    Ingest NASDAQ 100 price data.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        output_path: Output file path
        polygon_api_key: Polygon API key
        finnhub_api_key: Finnhub API key
        
    Returns:
        DataFrame with NASDAQ 100 price data
    """
    # Initialize ingester
    ingester = PriceDataIngester(polygon_api_key, finnhub_api_key)
    
    # Get NASDAQ 100 tickers
    tickers = ingester.get_nasdaq100_tickers()
    print(f"Found {len(tickers)} NASDAQ 100 tickers")
    
    # Get price data
    df = ingester.get_multiple_tickers(tickers, start_date, end_date)
    
    # Clean data
    df = ingester.clean_price_data(df)
    
    # Save if output path provided
    if output_path:
        ingester.save_price_data(df, output_path)
    
    return df
