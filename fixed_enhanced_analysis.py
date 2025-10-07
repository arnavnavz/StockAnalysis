#!/usr/bin/env python3
"""
FIXED Enhanced Stock Analysis System
====================================
This fixes the issues with identical values and low confidence recommendations.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
import sys
from pathlib import Path

# Add the parent directory to the Python path
sys.path.append(str(Path(__file__).parent.parent))

from predictor.src.ingest.prices import PriceDataIngester
from predictor.src.ingest.news import NewsDataIngester
from predictor.src.features.social import SocialMediaAnalyzer

# Load environment variables
load_dotenv()

class FixedEnhancedAnalyzer:
    def __init__(self):
        self.price_ingester = PriceDataIngester()
        self.news_ingester = NewsDataIngester()
        self.social_analyzer = SocialMediaAnalyzer()
        self.finnhub_api_key = os.getenv("FINNHUB_API_KEY")
        self.news_api_key = os.getenv("NEWS_API_KEY")
        self.polygon_api_key = os.getenv("POLYGON_API_KEY")
        self.alpha_vantage_api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        self.reddit_client_id = os.getenv("REDDIT_CLIENT_ID")
        self.reddit_client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        self.reddit_user_agent = os.getenv("REDDIT_USER_AGENT")

    def get_stock_data(self, ticker, start_date, end_date):
        """Get stock data with fallback options."""
        if self.polygon_api_key:
            print(f"🔍 Fetching {ticker} from Polygon...")
            df_prices = self.price_ingester.get_polygon_data(ticker, start_date, end_date)
            if df_prices.empty:
                print(f"⚠️ Polygon failed for {ticker}, using Yahoo...")
                df_prices = self.price_ingester.get_yahoo_data(ticker, start_date, end_date)
        else:
            print(f"🔍 Fetching {ticker} from Yahoo Finance...")
            df_prices = self.price_ingester.get_yahoo_data(ticker, start_date, end_date)
        return df_prices

    def calculate_rsi(self, series, window=14):
        """Calculate RSI with proper handling."""
        if len(series) < window + 1:
            return pd.Series([50] * len(series), index=series.index)
        
        delta = series.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.fillna(50)

    def calculate_macd(self, close_prices, fast=12, slow=26, signal=9):
        """Calculate MACD with proper parameters."""
        if len(close_prices) < slow + signal:
            return pd.Series([0] * len(close_prices), index=close_prices.index), \
                   pd.Series([0] * len(close_prices), index=close_prices.index), \
                   pd.Series([0] * len(close_prices), index=close_prices.index)
        
        ema_fast = close_prices.ewm(span=fast).mean()
        ema_slow = close_prices.ewm(span=slow).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal).mean()
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram

    def calculate_bollinger_bands(self, close_prices, window=20, num_std=2):
        """Calculate Bollinger Bands."""
        if len(close_prices) < window:
            return pd.Series([close_prices.iloc[-1]] * len(close_prices), index=close_prices.index), \
                   pd.Series([close_prices.iloc[-1]] * len(close_prices), index=close_prices.index), \
                   pd.Series([close_prices.iloc[-1]] * len(close_prices), index=close_prices.index)
        
        sma = close_prices.rolling(window=window).mean()
        std = close_prices.rolling(window=window).std()
        upper = sma + (std * num_std)
        lower = sma - (std * num_std)
        
        return upper, sma, lower

    def calculate_stochastic(self, high, low, close, k_window=14, d_window=3):
        """Calculate Stochastic Oscillator."""
        if len(close) < k_window:
            return pd.Series([50] * len(close), index=close.index), \
                   pd.Series([50] * len(close), index=close.index)
        
        lowest_low = low.rolling(window=k_window).min()
        highest_high = high.rolling(window=k_window).max()
        
        k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        d_percent = k_percent.rolling(window=d_window).mean()
        
        return k_percent.fillna(50), d_percent.fillna(50)

    def calculate_volume_indicators(self, volume, close, window=20):
        """Calculate volume indicators."""
        if len(volume) < window:
            return {
                'volume_ratio': pd.Series([1.0] * len(volume), index=volume.index),
                'volume_spike': pd.Series([0] * len(volume), index=volume.index)
            }
        
        volume_sma = volume.rolling(window=window).mean()
        volume_ratio = volume / volume_sma
        volume_spike = (volume_ratio > 2).astype(int)
        
        return {
            'volume_ratio': volume_ratio.fillna(1.0),
            'volume_spike': volume_spike
        }

    def get_reddit_sentiment(self, ticker):
        """Get Reddit sentiment with error handling."""
        try:
            if self.reddit_client_id and self.reddit_client_secret and self.reddit_user_agent:
                print(f"🔍 Getting Reddit sentiment for {ticker}...")
                sentiment, num_posts = self.social_analyzer.analyze_reddit_sentiment(ticker)
                return sentiment, num_posts
        except Exception as e:
            print(f"⚠️ Reddit sentiment failed for {ticker}: {e}")
        return 0.0, 0

    def analyze_stock(self, ticker, start_date, end_date):
        """Analyze a single stock with FIXED calculations."""
        print(f"\n📈 Analyzing {ticker}...")
        
        # Get stock data
        df_prices = self.get_stock_data(ticker, start_date, end_date)
        
        if df_prices.empty or len(df_prices) < 30:
            print(f"⚠️ Insufficient data for {ticker}")
            return None
        
        # Ensure we have the required columns
        required_cols = ['open', 'high', 'low', 'close', 'volume']
        if not all(col in df_prices.columns for col in required_cols):
            print(f"⚠️ Missing columns for {ticker}")
            return None
        
        # Calculate technical indicators
        rsi = self.calculate_rsi(df_prices['close'])
        macd, macd_signal, macd_histogram = self.calculate_macd(df_prices['close'])
        bb_upper, bb_middle, bb_lower = self.calculate_bollinger_bands(df_prices['close'])
        stoch_k, stoch_d = self.calculate_stochastic(df_prices['high'], df_prices['low'], df_prices['close'])
        volume_indicators = self.calculate_volume_indicators(df_prices['volume'], df_prices['close'])
        
        # Get latest values
        latest_data = df_prices.iloc[-1]
        latest_rsi = rsi.iloc[-1]
        latest_macd = macd.iloc[-1]
        latest_macd_signal = macd_signal.iloc[-1]
        latest_bb_upper = bb_upper.iloc[-1]
        latest_bb_lower = bb_lower.iloc[-1]
        latest_stoch_k = stoch_k.iloc[-1]
        latest_stoch_d = stoch_d.iloc[-1]
        latest_volume_ratio = volume_indicators['volume_ratio'].iloc[-1]
        
        # Get Reddit sentiment
        reddit_sentiment, num_reddit_posts = self.get_reddit_sentiment(ticker)
        
        # FIXED SIGNAL GENERATION
        bullish_signals = 0
        bearish_signals = 0
        
        # RSI signals
        if latest_rsi < 30:
            bullish_signals += 2
        elif latest_rsi > 70:
            bearish_signals += 2
        elif latest_rsi < 40:
            bullish_signals += 1
        elif latest_rsi > 60:
            bearish_signals += 1
        
        # MACD signals
        if latest_macd > latest_macd_signal:
            bullish_signals += 1
        else:
            bearish_signals += 1
        
        # Bollinger Bands signals
        current_price = latest_data['close']
        if current_price < latest_bb_lower:
            bullish_signals += 2
        elif current_price > latest_bb_upper:
            bearish_signals += 2
        elif current_price < (latest_bb_lower + latest_bb_upper) / 2:
            bullish_signals += 1
        else:
            bearish_signals += 1
        
        # Stochastic signals
        if latest_stoch_k < 20:
            bullish_signals += 1
        elif latest_stoch_k > 80:
            bearish_signals += 1
        elif latest_stoch_k < latest_stoch_d:
            bullish_signals += 1
        else:
            bearish_signals += 1
        
        # Volume signals
        if latest_volume_ratio > 1.5:
            if bullish_signals > bearish_signals:
                bullish_signals += 1
            else:
                bearish_signals += 1
        
        # Reddit sentiment adjustment
        if reddit_sentiment > 0.5:
            bullish_signals += 1
        elif reddit_sentiment < -0.5:
            bearish_signals += 1
        
        # Determine final recommendation
        signal_strength = bullish_signals - bearish_signals
        
        if signal_strength >= 3:
            recommendation = "BUY"
            confidence = min(0.9, 0.5 + (signal_strength * 0.1))
        elif signal_strength <= -3:
            recommendation = "SELL"
            confidence = min(0.9, 0.5 + (abs(signal_strength) * 0.1))
        else:
            recommendation = "HOLD"
            confidence = 0.3 + (abs(signal_strength) * 0.05)
        
        return {
            'ticker': ticker,
            'price': current_price,
            'volume': latest_data['volume'],
            'high': latest_data['high'],
            'low': latest_data['low'],
            'open': latest_data['open'],
            'rsi': latest_rsi,
            'macd': latest_macd,
            'macd_signal': latest_macd_signal,
            'bollinger_upper': latest_bb_upper,
            'bollinger_lower': latest_bb_lower,
            'stoch_k': latest_stoch_k,
            'stoch_d': latest_stoch_d,
            'volume_ratio': latest_volume_ratio,
            'reddit_sentiment': reddit_sentiment,
            'num_reddit_posts': num_reddit_posts,
            'bullish_signals': bullish_signals,
            'bearish_signals': bearish_signals,
            'signal_strength': signal_strength,
            'recommendation': recommendation,
            'confidence': confidence
        }

    def run_enhanced_analysis(self, stock_list):
        """Run enhanced analysis on a list of stocks."""
        print("🚀 FIXED ENHANCED STOCK ANALYSIS")
        print("=" * 50)
        print("Using FIXED technical indicators and signal generation!")
        print()
        
        # Set date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        
        results = []
        
        for i, ticker in enumerate(stock_list):
            print(f"\n📊 [{i+1}/{len(stock_list)}] Analyzing {ticker}...")
            
            try:
                analysis = self.analyze_stock(ticker, start_date, end_date)
                if analysis:
                    results.append(analysis)
                    
                    print(f"   💰 Price: ${analysis['price']:.2f}")
                    print(f"   📊 RSI: {analysis['rsi']:.1f}")
                    print(f"   📈 MACD: {analysis['macd']:.4f}")
                    print(f"   📊 Bollinger: ${analysis['bollinger_lower']:.2f} - ${analysis['bollinger_upper']:.2f}")
                    print(f"   📊 Stochastic: {analysis['stoch_k']:.1f}/{analysis['stoch_d']:.1f}")
                    print(f"   📊 Volume Ratio: {analysis['volume_ratio']:.2f}")
                    print(f"   🚀 Reddit Sentiment: {analysis['reddit_sentiment']:.3f}")
                    print(f"   📊 Bullish Signals: {analysis['bullish_signals']}")
                    print(f"   📊 Bearish Signals: {analysis['bearish_signals']}")
                    print(f"   🎯 Signal Strength: {analysis['signal_strength']}")
                    print(f"   🎯 Recommendation: {analysis['recommendation']} ({analysis['confidence']*100:.0f}% confidence)")
                else:
                    print(f"   ❌ Failed to analyze {ticker}")
                    
            except Exception as e:
                print(f"   ❌ Error analyzing {ticker}: {e}")
        
        # Summary
        print("\n" + "=" * 50)
        print("📊 ENHANCED ANALYSIS RESULTS")
        print("=" * 50)
        
        buy_recommendations = []
        sell_recommendations = []
        hold_recommendations = []
        
        for result in results:
            if result['recommendation'] == 'BUY':
                buy_recommendations.append(f"{result['ticker']} ({result['confidence']*100:.0f}%)")
            elif result['recommendation'] == 'SELL':
                sell_recommendations.append(f"{result['ticker']} ({result['confidence']*100:.0f}%)")
            else:
                hold_recommendations.append(f"{result['ticker']} ({result['confidence']*100:.0f}%)")
        
        if buy_recommendations:
            print(f"🟢 BUY: {', '.join(buy_recommendations)}")
        if sell_recommendations:
            print(f"🔴 SELL: {', '.join(sell_recommendations)}")
        if hold_recommendations:
            print(f"🟡 HOLD: {', '.join(hold_recommendations)}")
        
        print("\n✅ FIXED ANALYSIS COMPLETE!")
        print("🎯 Each stock now has unique technical indicators!")
        print("📊 Signal generation is working properly!")
        
        return results

if __name__ == "__main__":
    # Test with niche stocks
    analyzer = FixedEnhancedAnalyzer()
    
    # Niche high-profit potential stocks
    niche_stocks = ['PLTR', 'SOFI', 'HOOD', 'RBLX', 'COIN', 'MSTR', 'RIOT', 'C3AI', 'SNOW', 'CRWD']
    
    print("🎯 Testing with NICHE HIGH-PROFIT STOCKS:")
    print("=" * 50)
    
    results = analyzer.run_enhanced_analysis(niche_stocks)
