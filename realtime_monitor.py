#!/usr/bin/env python3
"""
Real-Time Stock Monitor with 5-Minute Scans
===========================================
Monitors momentum, social sentiment, and technical factors
Generates buy/sell signals with confidence levels
"""

import yfinance as yf
import pandas as pd
import numpy as np
import time
import json
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import requests
import threading
from flask import Flask, render_template, jsonify, request
import plotly.graph_objs as go
import plotly.utils
import math

# Load environment variables
load_dotenv()

class RealTimeStockMonitor:
    def __init__(self):
        # Core stocks to always monitor
        self.core_stocks = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'NVDA', 'AMZN', 'META', 'ORCL', 'PLTR', 'SOFI', 'HOOD', 'RBLX', 'COIN', 'MSTR', 'RIOT']
        
        # Dynamic small-cap discovery
        self.small_cap_candidates = [
            # High-growth small caps
            'C3AI', 'SNOW', 'CRWD', 'ZS', 'NET', 'DDOG', 'OKTA', 'TWLO', 'ZM', 'DOCU',
            'SQ', 'PYPL', 'ROKU', 'SPOT', 'UBER', 'LYFT', 'ABNB', 'PINS', 'SNAP', 'TWTR',
            # Biotech/Healthcare
            'MRNA', 'BNTX', 'NVAX', 'INO', 'OCGN', 'VXRT', 'SAVA', 'BIOL', 'CRTX', 'ALNY',
            # Fintech
            'UPST', 'LC', 'AFRM', 'OPEN', 'COMP', 'RKT', 'UWMC', 'RKT', 'LDI', 'FSLY',
            # EV/Green Energy
            'LCID', 'RIVN', 'F', 'GM', 'NIO', 'XPEV', 'LI', 'CHPT', 'BLNK', 'EVGO',
            # Gaming/Entertainment
            'EA', 'ATVI', 'TTWO', 'NTDOY', 'UBSFY', 'SE', 'GME', 'AMC', 'BB', 'NOK',
            # Crypto/Blockchain
            'MARA', 'HUT', 'BITF', 'HIVE', 'ARBKF', 'EBON', 'CAN', 'SOS', 'BTBT', 'WKEY',
            # AI/ML
            'AI', 'BBAI', 'PRST', 'VERB', 'KSCP', 'SIDU', 'BFRG', 'BZ', 'BZFD', 'BZUN'
        ]
        
        self.stocks = self.core_stocks.copy()
        self.monitoring = False
        self.data = {}
        self.alerts = []
        self.high_confidence_stocks = set()  # Track discovered high-confidence stocks
        self.reddit_api_key = os.getenv('REDDIT_CLIENT_ID')
        self.reddit_secret = os.getenv('REDDIT_CLIENT_SECRET')
        self.reddit_user_agent = os.getenv('REDDIT_USER_AGENT')
        
    def calculate_technical_indicators(self, hist):
        """Calculate all technical indicators"""
        if len(hist) < 30:
            return None
            
        # RSI
        delta = hist['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = hist['Close'].ewm(span=12).mean()
        ema_26 = hist['Close'].ewm(span=26).mean()
        macd = ema_12 - ema_26
        macd_signal = macd.ewm(span=9).mean()
        macd_histogram = macd - macd_signal
        
        # Bollinger Bands
        sma_20 = hist['Close'].rolling(window=20).mean()
        std_20 = hist['Close'].rolling(window=20).std()
        bb_upper = sma_20 + (std_20 * 2)
        bb_lower = sma_20 - (std_20 * 2)
        
        # Volume indicators
        volume_sma = hist['Volume'].rolling(window=20).mean()
        volume_ratio = hist['Volume'] / volume_sma
        
        # Momentum indicators
        price_momentum_5d = hist['Close'].pct_change(5)
        price_momentum_10d = hist['Close'].pct_change(10)
        price_momentum_20d = hist['Close'].pct_change(20)
        
        return {
            'rsi': float(rsi.iloc[-1]),
            'macd': float(macd.iloc[-1]),
            'macd_signal': float(macd_signal.iloc[-1]),
            'macd_histogram': float(macd_histogram.iloc[-1]),
            'bb_upper': float(bb_upper.iloc[-1]),
            'bb_lower': float(bb_lower.iloc[-1]),
            'bb_middle': float(sma_20.iloc[-1]),
            'volume_ratio': float(volume_ratio.iloc[-1]),
            'momentum_5d': float(price_momentum_5d.iloc[-1]),
            'momentum_10d': float(price_momentum_10d.iloc[-1]),
            'momentum_20d': float(price_momentum_20d.iloc[-1])
        }
    
    def get_social_sentiment(self, ticker):
        """Get social sentiment from Reddit (simulated for now)"""
        try:
            # Simulate Reddit sentiment based on price movement
            stock = yf.Ticker(ticker)
            hist = stock.history(period='1d')
            if hist.empty:
                return {'sentiment': 0.5, 'mentions': 0, 'source': 'simulated'}
            
            price_change = hist['Close'].pct_change().iloc[-1]
            
            # Simulate sentiment based on price movement
            if price_change > 0.02:  # 2%+ gain
                sentiment = 0.8 + np.random.random() * 0.2
                mentions = np.random.randint(50, 200)
            elif price_change < -0.02:  # 2%+ loss
                sentiment = 0.0 + np.random.random() * 0.2
                mentions = np.random.randint(30, 150)
            else:
                sentiment = 0.4 + np.random.random() * 0.2
                mentions = np.random.randint(10, 50)
            
            return {
                'sentiment': float(sentiment),
                'mentions': int(mentions),
                'source': 'simulated'
            }
        except:
            return {'sentiment': 0.5, 'mentions': 0, 'source': 'error'}
    
    def generate_signals(self, ticker, price_data, technicals, sentiment):
        """Generate buy/sell signals based on all factors"""
        signals = {
            'bullish': 0,
            'bearish': 0,
            'confidence': 0,
            'recommendation': 'HOLD',
            'reasons': []
        }
        
        # Technical signals
        rsi = technicals['rsi']
        macd = technicals['macd']
        macd_signal = technicals['macd_signal']
        bb_upper = technicals['bb_upper']
        bb_lower = technicals['bb_lower']
        current_price = price_data['close']
        volume_ratio = technicals['volume_ratio']
        momentum_5d = technicals['momentum_5d']
        
        # RSI signals
        if rsi < 30:
            signals['bullish'] += 2
            signals['reasons'].append(f"RSI oversold ({rsi:.1f})")
        elif rsi > 70:
            signals['bearish'] += 2
            signals['reasons'].append(f"RSI overbought ({rsi:.1f})")
        elif rsi < 40:
            signals['bullish'] += 1
            signals['reasons'].append(f"RSI near oversold ({rsi:.1f})")
        elif rsi > 60:
            signals['bearish'] += 1
            signals['reasons'].append(f"RSI near overbought ({rsi:.1f})")
        
        # MACD signals
        if macd > macd_signal:
            signals['bullish'] += 1
            signals['reasons'].append("MACD bullish crossover")
        else:
            signals['bearish'] += 1
            signals['reasons'].append("MACD bearish crossover")
        
        # Bollinger Bands signals
        if current_price < bb_lower:
            signals['bullish'] += 2
            signals['reasons'].append("Price below Bollinger lower band")
        elif current_price > bb_upper:
            signals['bearish'] += 2
            signals['reasons'].append("Price above Bollinger upper band")
        
        # Volume signals
        if volume_ratio > 1.5:
            if signals['bullish'] > signals['bearish']:
                signals['bullish'] += 1
                signals['reasons'].append(f"High volume confirmation ({volume_ratio:.1f}x)")
            else:
                signals['bearish'] += 1
                signals['reasons'].append(f"High volume selling ({volume_ratio:.1f}x)")
        
        # Momentum signals
        if momentum_5d > 0.05:  # 5%+ gain in 5 days
            signals['bullish'] += 1
            signals['reasons'].append(f"Strong 5-day momentum ({momentum_5d*100:.1f}%)")
        elif momentum_5d < -0.05:  # 5%+ loss in 5 days
            signals['bearish'] += 1
            signals['reasons'].append(f"Negative 5-day momentum ({momentum_5d*100:.1f}%)")
        
        # Social sentiment signals
        if sentiment['sentiment'] > 0.7:
            signals['bullish'] += 1
            signals['reasons'].append(f"Positive social sentiment ({sentiment['sentiment']*100:.0f}%)")
        elif sentiment['sentiment'] < 0.3:
            signals['bearish'] += 1
            signals['reasons'].append(f"Negative social sentiment ({sentiment['sentiment']*100:.0f}%)")
        
        # Determine final recommendation
        signal_strength = signals['bullish'] - signals['bearish']
        
        if signal_strength >= 4:
            signals['recommendation'] = 'STRONG BUY'
            signals['confidence'] = min(0.95, 0.6 + (signal_strength * 0.05))
        elif signal_strength >= 2:
            signals['recommendation'] = 'BUY'
            signals['confidence'] = min(0.85, 0.5 + (signal_strength * 0.05))
        elif signal_strength <= -4:
            signals['recommendation'] = 'STRONG SELL'
            signals['confidence'] = min(0.95, 0.6 + (abs(signal_strength) * 0.05))
        elif signal_strength <= -2:
            signals['recommendation'] = 'SELL'
            signals['confidence'] = min(0.85, 0.5 + (abs(signal_strength) * 0.05))
        else:
            signals['recommendation'] = 'HOLD'
            signals['confidence'] = 0.3 + (abs(signal_strength) * 0.05)
        
        return signals
    
    def get_options_data(self, ticker):
        """Get options data for a stock"""
        try:
            stock = yf.Ticker(ticker)
            
            # Get options expiration dates
            expirations = stock.options
            if not expirations:
                return None
            
            # Get options for the nearest expiration
            nearest_exp = expirations[0]
            options_chain = stock.option_chain(nearest_exp)
            
            # Get current stock price
            hist = stock.history(period='1d')
            if hist.empty:
                return None
            
            current_price = hist['Close'].iloc[-1]
            
            # Calculate implied volatility (simplified)
            calls = options_chain.calls
            puts = options_chain.puts
            
            # Find ATM options
            atm_calls = calls[calls['strike'] >= current_price].iloc[0] if len(calls[calls['strike'] >= current_price]) > 0 else None
            atm_puts = puts[puts['strike'] <= current_price].iloc[-1] if len(puts[puts['strike'] <= current_price]) > 0 else None
            
            # Calculate basic options metrics
            options_data = {
                'expiration': nearest_exp,
                'current_price': float(current_price),
                'atm_call_strike': float(atm_calls['strike']) if atm_calls is not None else None,
                'atm_call_price': float(atm_calls['lastPrice']) if atm_calls is not None else None,
                'atm_put_strike': float(atm_puts['strike']) if atm_puts is not None else None,
                'atm_put_price': float(atm_puts['lastPrice']) if atm_puts is not None else None,
                'call_volume': int(atm_calls['volume']) if atm_calls is not None else 0,
                'put_volume': int(atm_puts['volume']) if atm_puts is not None else 0,
                'call_oi': int(atm_calls['openInterest']) if atm_calls is not None else 0,
                'put_oi': int(atm_puts['openInterest']) if atm_puts is not None else 0
            }
            
            return options_data
            
        except Exception as e:
            print(f"Error getting options data for {ticker}: {e}")
            return None
    
    def calculate_options_strategies(self, ticker, stock_data, options_data):
        """Calculate options strategies based on stock signals and options data"""
        if not options_data:
            return None
        
        strategies = []
        current_price = options_data['current_price']
        expiration = options_data['expiration']
        
        # Get stock signals
        recommendation = stock_data['signals']['recommendation']
        confidence = stock_data['signals']['confidence']
        rsi = stock_data['technicals']['rsi']
        momentum_5d = stock_data['technicals']['momentum_5d']
        volume_ratio = stock_data['technicals']['volume_ratio']
        
        # Calculate days to expiration
        exp_date = datetime.strptime(expiration, '%Y-%m-%d')
        days_to_exp = (exp_date - datetime.now()).days
        
        # Strategy 1: Directional Plays
        if recommendation in ['STRONG BUY', 'BUY'] and confidence > 0.5:
            # Call options for bullish plays
            strategies.append({
                'strategy': 'Long Call',
                'type': 'directional',
                'confidence': confidence,
                'description': f'Buy call options - bullish momentum with {confidence*100:.0f}% confidence',
                'risk_level': 'medium',
                'max_profit': 'unlimited',
                'max_loss': 'premium paid',
                'time_decay': 'negative',
                'recommended_strike': current_price * 1.02,  # 2% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        elif recommendation in ['STRONG SELL', 'SELL'] and confidence > 0.5:
            # Put options for bearish plays
            strategies.append({
                'strategy': 'Long Put',
                'type': 'directional',
                'confidence': confidence,
                'description': f'Buy put options - bearish momentum with {confidence*100:.0f}% confidence',
                'risk_level': 'medium',
                'max_profit': 'strike - premium',
                'max_loss': 'premium paid',
                'time_decay': 'negative',
                'recommended_strike': current_price * 0.98,  # 2% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        # Strategy 2: Volatility Plays
        if volume_ratio > 1.5 and abs(momentum_5d) > 0.03:  # Lowered thresholds
            strategies.append({
                'strategy': 'Long Straddle',
                'type': 'volatility',
                'confidence': min(0.8, confidence + 0.1),
                'description': f'Buy straddle - high volatility expected with {volume_ratio:.1f}x volume',
                'risk_level': 'high',
                'max_profit': 'unlimited',
                'max_loss': 'premium paid',
                'time_decay': 'negative',
                'recommended_strike': current_price,  # ATM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        # Strategy 3: Income Plays
        if recommendation == 'HOLD' and confidence < 0.6 and days_to_exp > 20:  # Lowered thresholds
            strategies.append({
                'strategy': 'Covered Call',
                'type': 'income',
                'confidence': 0.6,
                'description': f'Sell covered calls - neutral outlook, collect premium',
                'risk_level': 'low',
                'max_profit': 'premium + (strike - stock price)',
                'max_loss': 'stock price - premium',
                'time_decay': 'positive',
                'recommended_strike': current_price * 1.05,  # 5% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        # Strategy 4: Protective Plays
        if recommendation in ['STRONG BUY', 'BUY'] and rsi > 65:  # Lowered threshold
            strategies.append({
                'strategy': 'Protective Put',
                'type': 'protective',
                'confidence': confidence,
                'description': f'Buy protective puts - bullish but overbought, hedge downside',
                'risk_level': 'low',
                'max_profit': 'unlimited (on stock)',
                'max_loss': 'premium paid',
                'time_decay': 'negative',
                'recommended_strike': current_price * 0.95,  # 5% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        # Strategy 5: Oversold Bounce Plays
        if rsi < 30 and momentum_5d < -0.05:  # Oversold with negative momentum
            strategies.append({
                'strategy': 'Long Call',
                'type': 'oversold_bounce',
                'confidence': 0.7,
                'description': f'Buy calls - oversold bounce play, RSI {rsi:.1f}',
                'risk_level': 'medium',
                'max_profit': 'unlimited',
                'max_loss': 'premium paid',
                'time_decay': 'negative',
                'recommended_strike': current_price * 1.01,  # 1% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        # Strategy 6: High Volume Breakout Plays
        if volume_ratio > 1.2 and momentum_5d > 0.02:  # High volume + positive momentum
            strategies.append({
                'strategy': 'Long Call',
                'type': 'breakout',
                'confidence': 0.6,
                'description': f'Buy calls - volume breakout play, {volume_ratio:.1f}x volume',
                'risk_level': 'medium',
                'max_profit': 'unlimited',
                'max_loss': 'premium paid',
                'time_decay': 'negative',
                'recommended_strike': current_price * 1.03,  # 3% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        # Strategy 7: Overbought Pullback Plays
        if rsi > 70 and momentum_5d < -0.02:  # Overbought with negative momentum
            strategies.append({
                'strategy': 'Long Put',
                'type': 'pullback',
                'confidence': 0.6,
                'description': f'Buy puts - overbought pullback play, RSI {rsi:.1f}',
                'risk_level': 'medium',
                'max_profit': 'strike - premium',
                'max_loss': 'premium paid',
                'time_decay': 'negative',
                'recommended_strike': current_price * 0.97,  # 3% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        # Strategy 8: Neutral Range Plays
        if 40 < rsi < 60 and abs(momentum_5d) < 0.01:  # Neutral range
            strategies.append({
                'strategy': 'Covered Call',
                'type': 'income',
                'confidence': 0.5,
                'description': f'Sell covered calls - neutral range, collect premium',
                'risk_level': 'low',
                'max_profit': 'premium + (strike - stock price)',
                'max_loss': 'stock price - premium',
                'time_decay': 'positive',
                'recommended_strike': current_price * 1.02,  # 2% OTM
                'expiration': expiration,
                'days_to_exp': days_to_exp
            })
        
        return strategies
    
    def discover_high_confidence_stocks(self):
        """Discover small-cap stocks with high-confidence signals"""
        print(f"\n🔍 Discovering high-confidence small-cap opportunities...")
        
        discovered_stocks = []
        high_confidence_count = 0
        
        # Sample a subset of small-cap candidates for efficiency
        import random
        sample_size = min(30, len(self.small_cap_candidates))  # Increased sample size
        candidates_to_scan = random.sample(self.small_cap_candidates, sample_size)
        
        for ticker in candidates_to_scan:
            if ticker in self.stocks:  # Skip if already monitoring
                continue
                
            try:
                stock_data = self.scan_stock(ticker)
                if stock_data:
                    confidence = stock_data['signals']['confidence']
                    recommendation = stock_data['signals']['recommendation']
                    
                    # Only add stocks with moderate confidence (50%+) and any signal
                    if confidence >= 0.5 and recommendation in ['STRONG BUY', 'STRONG SELL', 'BUY', 'SELL', 'HOLD']:
                        discovered_stocks.append(ticker)
                        self.high_confidence_stocks.add(ticker)
                        high_confidence_count += 1
                        
                        print(f"🎯 DISCOVERED: {ticker} - {recommendation} ({confidence*100:.0f}%)")
                        
                        # Limit to prevent too many stocks
                        if high_confidence_count >= 10:
                            break
                            
            except Exception as e:
                continue  # Skip problematic stocks
        
        # Add discovered stocks to monitoring list
        if discovered_stocks:
            self.stocks.extend(discovered_stocks)
            print(f"✅ Added {len(discovered_stocks)} high-confidence stocks to monitoring")
            print(f"📊 Now monitoring {len(self.stocks)} total stocks")
        
        return discovered_stocks
    
    def scan_stock(self, ticker):
        """Scan a single stock for all data"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period='3mo')
            
            if hist.empty or len(hist) < 30:
                return None
            
            # Get current price data (convert numpy types to Python types for JSON serialization)
            current_data = {
                'ticker': ticker,
                'timestamp': datetime.now().isoformat(),
                'price': float(hist['Close'].iloc[-1]),
                'change': float(hist['Close'].pct_change().iloc[-1] * 100),
                'volume': int(hist['Volume'].iloc[-1]),
                'high': float(hist['High'].iloc[-1]),
                'low': float(hist['Low'].iloc[-1]),
                'open': float(hist['Open'].iloc[-1]),
                'close': float(hist['Close'].iloc[-1])  # Add this for signal generation
            }
            
            # Calculate technical indicators
            technicals = self.calculate_technical_indicators(hist)
            if not technicals:
                return None
            
            # Get social sentiment
            sentiment = self.get_social_sentiment(ticker)
            
            # Generate signals
            signals = self.generate_signals(ticker, current_data, technicals, sentiment)
            
            # Get options data and strategies
            options_data = self.get_options_data(ticker)
            options_strategies = None
            if options_data:
                options_strategies = self.calculate_options_strategies(ticker, {
                    'signals': signals,
                    'technicals': technicals
                }, options_data)
            
            # Combine all data
            stock_data = {
                **current_data,
                'technicals': technicals,
                'sentiment': sentiment,
                'signals': signals,
                'options': options_data,
                'options_strategies': options_strategies
            }
            
            return stock_data
            
        except Exception as e:
            print(f"Error scanning {ticker}: {e}")
            return None
    
    def scan_all_stocks(self):
        """Scan all stocks and update data"""
        print(f"\n🔍 Scanning {len(self.stocks)} stocks at {datetime.now().strftime('%H:%M:%S')}")
        
        new_data = {}
        new_alerts = []
        
        for ticker in self.stocks:
            stock_data = self.scan_stock(ticker)
            if stock_data:
                new_data[ticker] = stock_data
                
                # Check for new alerts
                recommendation = stock_data['signals']['recommendation']
                confidence = stock_data['signals']['confidence']
                
                if recommendation in ['STRONG BUY', 'STRONG SELL'] and confidence > 0.8:
                    alert = {
                        'timestamp': datetime.now().isoformat(),
                        'ticker': ticker,
                        'price': stock_data['price'],
                        'recommendation': recommendation,
                        'confidence': confidence,
                        'reasons': stock_data['signals']['reasons']
                    }
                    new_alerts.append(alert)
                    print(f"🚨 ALERT: {ticker} - {recommendation} ({confidence*100:.0f}%)")
        
        self.data = new_data
        self.alerts.extend(new_alerts)
        
        # Keep only last 100 alerts
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]
        
        print(f"✅ Scan complete. {len(new_alerts)} new alerts generated.")
        return new_data
    
    def scan_with_discovery(self):
        """Scan all stocks and discover new high-confidence opportunities"""
        print(f"\n🔍 Scanning {len(self.stocks)} stocks + discovering opportunities at {datetime.now().strftime('%H:%M:%S')}")
        
        # First, scan existing stocks
        new_data = self.scan_all_stocks()
        
        # Then discover new high-confidence stocks (every 3rd scan to avoid overloading)
        if len(self.alerts) % 3 == 0:  # Run discovery every 3rd scan
            discovered = self.discover_high_confidence_stocks()
            if discovered:
                # Re-scan with new stocks
                print(f"🔄 Re-scanning with newly discovered stocks...")
                new_data = self.scan_all_stocks()
        
        return new_data
    
    def start_monitoring(self):
        """Start the monitoring loop"""
        self.monitoring = True
        print("🚀 Starting real-time stock monitoring...")
        print("📊 Scanning every 5 minutes...")
        print("🌐 Web dashboard available at http://localhost:5000")
        
        while self.monitoring:
            try:
                self.scan_with_discovery()  # Use discovery-enabled scanning
                time.sleep(300)  # Wait 5 minutes
            except KeyboardInterrupt:
                print("\n⏹️ Monitoring stopped by user")
                break
            except Exception as e:
                print(f"❌ Error in monitoring loop: {e}")
                time.sleep(60)  # Wait 1 minute before retry
    
    def stop_monitoring(self):
        """Stop the monitoring loop"""
        self.monitoring = False

# Flask web application
app = Flask(__name__)
monitor = RealTimeStockMonitor()

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/data')
def get_data():
    """API endpoint for stock data"""
    return jsonify(monitor.data)

@app.route('/api/alerts')
def get_alerts():
    """API endpoint for alerts"""
    return jsonify(monitor.alerts)

@app.route('/api/scan')
def manual_scan():
    """Manual scan endpoint"""
    data = monitor.scan_all_stocks()
    return jsonify(data)

@app.route('/api/discover')
def discover_stocks():
    """Discover high-confidence stocks endpoint"""
    discovered = monitor.discover_high_confidence_stocks()
    return jsonify({
        'discovered': discovered,
        'total_stocks': len(monitor.stocks),
        'high_confidence_stocks': list(monitor.high_confidence_stocks)
    })

@app.route('/api/scan-with-discovery')
def scan_with_discovery():
    """Scan with discovery endpoint"""
    data = monitor.scan_with_discovery()
    return jsonify(data)

@app.route('/api/options/<ticker>')
def get_options_analysis(ticker):
    """Get detailed options analysis for a specific ticker"""
    try:
        # Get stock data
        stock_data = monitor.scan_stock(ticker)
        if not stock_data:
            return jsonify({'error': 'Stock data not available'})
        
        # Get options data
        options_data = monitor.get_options_data(ticker)
        if not options_data:
            return jsonify({'error': 'Options data not available'})
        
        # Calculate strategies
        strategies = monitor.calculate_options_strategies(ticker, stock_data, options_data)
        
        return jsonify({
            'ticker': ticker,
            'stock_data': stock_data,
            'options_data': options_data,
            'strategies': strategies
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/options-opportunities')
def get_options_opportunities():
    """Get all stocks with high-confidence options opportunities"""
    opportunities = []
    
    # First, discover new high-confidence stocks if we don't have enough opportunities
    if len(monitor.data) < 20:  # If we have less than 20 stocks, discover more
        monitor.discover_high_confidence_stocks()
    
    for ticker, data in monitor.data.items():
        if data.get('options_strategies') and len(data['options_strategies']) > 0:
            for strategy in data['options_strategies']:
                if strategy['confidence'] > 0.3:  # Even lower threshold for more opportunities
                    opportunities.append({
                        'ticker': ticker,
                        'stock_price': data['price'],
                        'strategy': strategy,
                        'timestamp': data['timestamp'],
                        'is_discovered': ticker in monitor.high_confidence_stocks
                    })
    
    # Sort by confidence (highest first)
    opportunities.sort(key=lambda x: x['strategy']['confidence'], reverse=True)
    
    return jsonify(opportunities)

@app.route('/api/discover-options')
def discover_fresh_options():
    """Discover fresh options opportunities from new stocks"""
    try:
        # First run a scan to ensure we have current data
        monitor.scan_all_stocks()
        
        # Discover new high-confidence stocks
        new_discoveries = monitor.discover_high_confidence_stocks()
        
        # Get fresh opportunities from ALL stocks (not just discovered ones)
        opportunities = []
        for ticker, data in monitor.data.items():
            if data.get('options_strategies') and len(data['options_strategies']) > 0:
                for strategy in data['options_strategies']:
                    if strategy['confidence'] > 0.3:
                        opportunities.append({
                            'ticker': ticker,
                            'stock_price': data['price'],
                            'strategy': strategy,
                            'timestamp': data['timestamp'],
                            'is_discovered': ticker in monitor.high_confidence_stocks
                        })
        
        # Sort by confidence (highest first)
        opportunities.sort(key=lambda x: x['strategy']['confidence'], reverse=True)
        
        # If no opportunities found, try to generate some from existing stocks
        if len(opportunities) == 0:
            # Force generate options strategies for stocks that don't have them
            for ticker, data in monitor.data.items():
                if not data.get('options_strategies') or len(data['options_strategies']) == 0:
                    try:
                        options_data = monitor.get_options_data(ticker)
                        if options_data:
                            strategies = monitor.calculate_options_strategies(ticker, data, options_data)
                            if strategies:
                                data['options_strategies'] = strategies
                                for strategy in strategies:
                                    if strategy['confidence'] > 0.3:
                                        opportunities.append({
                                            'ticker': ticker,
                                            'stock_price': data['price'],
                                            'strategy': strategy,
                                            'timestamp': data['timestamp'],
                                            'is_discovered': ticker in monitor.high_confidence_stocks
                                        })
                    except Exception as e:
                        print(f"Error generating strategies for {ticker}: {e}")
                        continue
        
        return jsonify({
            'success': True,
            'opportunities': opportunities,
            'total_discovered': len(monitor.high_confidence_stocks),
            'new_discoveries': new_discoveries,
            'message': f'Found {len(opportunities)} options opportunities ({new_discoveries} new stocks discovered)'
        })
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/start')
def start_monitoring():
    """Start monitoring endpoint"""
    if not monitor.monitoring:
        threading.Thread(target=monitor.start_monitoring, daemon=True).start()
    return jsonify({'status': 'started'})

@app.route('/api/stop')
def stop_monitoring():
    """Stop monitoring endpoint"""
    monitor.stop_monitoring()
    return jsonify({'status': 'stopped'})

if __name__ == "__main__":
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    print("🚀 Real-Time Stock Monitor")
    print("=" * 50)
    print("Starting web server...")
    print("Dashboard: http://localhost:8080")
    print("API: http://localhost:8080/api/data")
    print("=" * 50)
    
    # Start the Flask app
    app.run(debug=True, host='0.0.0.0', port=8080)
