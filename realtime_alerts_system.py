#!/usr/bin/env python3
"""Real-time alerts system for day trading."""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import time
import yfinance as yf
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import json
import threading
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class RealTimeAlerts:
    def __init__(self):
        self.alerts_enabled = True
        self.alert_history = []
        self.monitored_stocks = []
        self.alert_conditions = {}
        self.email_config = self.load_email_config()
        
    def load_email_config(self):
        """Load email configuration from environment variables."""
        return {
            'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
            'smtp_port': int(os.getenv('SMTP_PORT', '587')),
            'email': os.getenv('ALERT_EMAIL'),
            'password': os.getenv('ALERT_EMAIL_PASSWORD'),
            'to_email': os.getenv('TO_EMAIL', os.getenv('ALERT_EMAIL'))
        }
    
    def get_realtime_price(self, symbol):
        """Get real-time price for a symbol."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            hist = ticker.history(period="1d", interval="1m")
            
            if not hist.empty:
                latest = hist.iloc[-1]
                return {
                    'symbol': symbol,
                    'price': latest['Close'],
                    'volume': latest['Volume'],
                    'high': latest['High'],
                    'low': latest['Low'],
                    'open': latest['Open'],
                    'timestamp': datetime.now(),
                    'change': latest['Close'] - latest['Open'],
                    'change_pct': ((latest['Close'] - latest['Open']) / latest['Open']) * 100
                }
        except Exception as e:
            print(f"Error getting price for {symbol}: {e}")
            return None
    
    def check_price_alerts(self, stock_data):
        """Check for price-based alerts."""
        alerts = []
        symbol = stock_data['symbol']
        price = stock_data['price']
        change_pct = stock_data['change_pct']
        
        # Price change alerts
        if abs(change_pct) > 2:
            alert_type = "PRICE_MOVEMENT"
            message = f"{symbol}: {change_pct:+.2f}% price change to ${price:.2f}"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'HIGH' if abs(change_pct) > 5 else 'MEDIUM',
                'timestamp': datetime.now()
            })
        
        # Volume alerts (if volume is significantly high)
        if stock_data['volume'] > 1000000:  # 1M+ volume
            alert_type = "VOLUME_SPIKE"
            message = f"{symbol}: High volume {stock_data['volume']:,} shares at ${price:.2f}"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'MEDIUM',
                'timestamp': datetime.now()
            })
        
        return alerts
    
    def check_technical_alerts(self, stock_data):
        """Check for technical indicator alerts."""
        alerts = []
        symbol = stock_data['symbol']
        price = stock_data['price']
        high = stock_data['high']
        low = stock_data['low']
        open_price = stock_data['open']
        
        # Calculate simple technical indicators
        daily_range = high - low
        range_position = (price - low) / daily_range if daily_range > 0 else 0.5
        
        # Range position alerts
        if range_position < 0.1:  # Near daily low
            alert_type = "OVERSOLD"
            message = f"{symbol}: Near daily low at ${price:.2f} (Range position: {range_position:.2f})"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'HIGH',
                'timestamp': datetime.now()
            })
        elif range_position > 0.9:  # Near daily high
            alert_type = "OVERBOUGHT"
            message = f"{symbol}: Near daily high at ${price:.2f} (Range position: {range_position:.2f})"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'HIGH',
                'timestamp': datetime.now()
            })
        
        # Momentum alerts
        change_pct = stock_data['change_pct']
        if change_pct > 3:
            alert_type = "BULLISH_MOMENTUM"
            message = f"{symbol}: Strong bullish momentum {change_pct:+.2f}% at ${price:.2f}"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'HIGH',
                'timestamp': datetime.now()
            })
        elif change_pct < -3:
            alert_type = "BEARISH_MOMENTUM"
            message = f"{symbol}: Strong bearish momentum {change_pct:+.2f}% at ${price:.2f}"
            alerts.append({
                'type': alert_type,
                'symbol': symbol,
                'message': message,
                'priority': 'HIGH',
                'timestamp': datetime.now()
            })
        
        return alerts
    
    def send_email_alert(self, alert):
        """Send email alert."""
        if not self.email_config['email'] or not self.email_config['password']:
            print("⚠️ Email not configured. Add ALERT_EMAIL and ALERT_EMAIL_PASSWORD to .env file")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['email']
            msg['To'] = self.email_config['to_email']
            msg['Subject'] = f"🚨 TRADING ALERT: {alert['symbol']} - {alert['type']}"
            
            body = f"""
🚨 REAL-TIME TRADING ALERT

Symbol: {alert['symbol']}
Type: {alert['type']}
Priority: {alert['priority']}
Time: {alert['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}

Message: {alert['message']}

This is an automated alert from your Real-Time Trading System.
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['email'], self.email_config['password'])
            text = msg.as_string()
            server.sendmail(self.email_config['email'], self.email_config['to_email'], text)
            server.quit()
            
            print(f"📧 Email alert sent for {alert['symbol']}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            return False
    
    def send_desktop_notification(self, alert):
        """Send desktop notification."""
        try:
            import plyer
            plyer.notification.notify(
                title=f"🚨 {alert['symbol']} Alert",
                message=alert['message'],
                timeout=10
            )
            print(f"🔔 Desktop notification sent for {alert['symbol']}")
            return True
        except ImportError:
            print("⚠️ plyer not installed. Install with: pip install plyer")
            return False
        except Exception as e:
            print(f"❌ Error sending desktop notification: {e}")
            return False
    
    def process_alert(self, alert):
        """Process and send alert."""
        print(f"🚨 ALERT: {alert['message']}")
        
        # Add to history
        self.alert_history.append(alert)
        
        # Send notifications based on priority
        if alert['priority'] == 'HIGH':
            self.send_email_alert(alert)
            self.send_desktop_notification(alert)
        elif alert['priority'] == 'MEDIUM':
            self.send_desktop_notification(alert)
        
        # Save to file
        self.save_alert_to_file(alert)
    
    def save_alert_to_file(self, alert):
        """Save alert to file for history."""
        alert_file = "trading_alerts.json"
        try:
            if os.path.exists(alert_file):
                with open(alert_file, 'r') as f:
                    alerts = json.load(f)
            else:
                alerts = []
            
            alert_data = {
                'timestamp': alert['timestamp'].isoformat(),
                'type': alert['type'],
                'symbol': alert['symbol'],
                'message': alert['message'],
                'priority': alert['priority']
            }
            alerts.append(alert_data)
            
            with open(alert_file, 'w') as f:
                json.dump(alerts, f, indent=2)
                
        except Exception as e:
            print(f"❌ Error saving alert: {e}")
    
    def monitor_stocks(self, symbols, check_interval=30):
        """Monitor stocks for alerts."""
        print(f"🚀 STARTING REAL-TIME ALERT MONITORING")
        print("=" * 60)
        print(f"📊 Monitoring {len(symbols)} stocks every {check_interval} seconds")
        print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        self.monitored_stocks = symbols
        alert_count = 0
        
        while self.alerts_enabled:
            try:
                print(f"🔍 Checking stocks at {datetime.now().strftime('%H:%M:%S')}...")
                
                for symbol in symbols:
                    stock_data = self.get_realtime_price(symbol)
                    if stock_data:
                        # Check for alerts
                        price_alerts = self.check_price_alerts(stock_data)
                        technical_alerts = self.check_technical_alerts(stock_data)
                        
                        all_alerts = price_alerts + technical_alerts
                        
                        for alert in all_alerts:
                            self.process_alert(alert)
                            alert_count += 1
                
                print(f"✅ Check complete. Total alerts: {alert_count}")
                print()
                
                # Wait for next check
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                print("\n🛑 Alert monitoring stopped by user")
                break
            except Exception as e:
                print(f"❌ Error in monitoring: {e}")
                time.sleep(check_interval)
        
        print(f"📊 Monitoring stopped. Total alerts generated: {alert_count}")
    
    def setup_custom_alerts(self):
        """Setup custom alert conditions."""
        print("🎯 SETTING UP CUSTOM ALERTS")
        print("=" * 40)
        
        # Price change alerts
        self.alert_conditions['price_change_threshold'] = 2.0  # 2% change
        self.alert_conditions['volume_threshold'] = 1000000   # 1M volume
        self.alert_conditions['range_position_low'] = 0.1     # Near daily low
        self.alert_conditions['range_position_high'] = 0.9   # Near daily high
        self.alert_conditions['momentum_threshold'] = 3.0    # 3% momentum
        
        print("✅ Custom alert conditions set:")
        print(f"   • Price change threshold: {self.alert_conditions['price_change_threshold']}%")
        print(f"   • Volume threshold: {self.alert_conditions['volume_threshold']:,} shares")
        print(f"   • Range position low: {self.alert_conditions['range_position_low']}")
        print(f"   • Range position high: {self.alert_conditions['range_position_high']}")
        print(f"   • Momentum threshold: {self.alert_conditions['momentum_threshold']}%")
        print()
    
    def show_alert_history(self):
        """Show recent alert history."""
        print("📊 ALERT HISTORY")
        print("=" * 40)
        
        if not self.alert_history:
            print("No alerts generated yet.")
            return
        
        recent_alerts = self.alert_history[-10:]  # Last 10 alerts
        
        for alert in recent_alerts:
            print(f"🚨 {alert['timestamp'].strftime('%H:%M:%S')} - {alert['symbol']} - {alert['type']}")
            print(f"   {alert['message']}")
            print(f"   Priority: {alert['priority']}")
            print()
    
    def stop_monitoring(self):
        """Stop alert monitoring."""
        self.alerts_enabled = False
        print("🛑 Alert monitoring stopped")

def setup_email_alerts():
    """Setup email alerts configuration."""
    print("📧 EMAIL ALERTS SETUP")
    print("=" * 40)
    print("To enable email alerts, add these to your .env file:")
    print()
    print("ALERT_EMAIL=your_email@gmail.com")
    print("ALERT_EMAIL_PASSWORD=your_app_password")
    print("TO_EMAIL=recipient_email@gmail.com")
    print()
    print("For Gmail:")
    print("1. Enable 2-factor authentication")
    print("2. Generate an App Password")
    print("3. Use the App Password (not your regular password)")
    print()
    print("For other email providers:")
    print("SMTP_SERVER=your_smtp_server")
    print("SMTP_PORT=587")
    print()

def main():
    """Main alert system."""
    print("🚀 REAL-TIME TRADING ALERTS SYSTEM")
    print("=" * 60)
    print("📊 Professional day trading alert system!")
    print()
    
    # Initialize alert system
    alerts = RealTimeAlerts()
    
    # Setup custom alerts
    alerts.setup_custom_alerts()
    
    # Setup email configuration
    setup_email_alerts()
    
    # Your stocks to monitor
    your_stocks = ['AAPL', 'MSFT', 'GOOGL', 'JPM', 'OPEN', 'PATH', 'AMZN', 'RR']
    
    print("📈 STOCKS TO MONITOR:")
    print("=" * 40)
    for i, stock in enumerate(your_stocks, 1):
        print(f"{i}. {stock}")
    print()
    
    print("🎯 ALERT TYPES:")
    print("=" * 40)
    print("• Price Movement Alerts (2%+ change)")
    print("• Volume Spike Alerts (1M+ shares)")
    print("• Oversold Alerts (Near daily low)")
    print("• Overbought Alerts (Near daily high)")
    print("• Momentum Alerts (3%+ momentum)")
    print()
    
    print("📊 MONITORING OPTIONS:")
    print("=" * 40)
    print("1. Start monitoring (30-second intervals)")
    print("2. Start monitoring (60-second intervals)")
    print("3. Start monitoring (custom interval)")
    print("4. Show alert history")
    print("5. Setup email alerts")
    print("6. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-6): ").strip()
            
            if choice == '1':
                print("🚀 Starting monitoring with 30-second intervals...")
                alerts.monitor_stocks(your_stocks, 30)
            elif choice == '2':
                print("🚀 Starting monitoring with 60-second intervals...")
                alerts.monitor_stocks(your_stocks, 60)
            elif choice == '3':
                interval = int(input("Enter interval in seconds: "))
                print(f"🚀 Starting monitoring with {interval}-second intervals...")
                alerts.monitor_stocks(your_stocks, interval)
            elif choice == '4':
                alerts.show_alert_history()
            elif choice == '5':
                setup_email_alerts()
            elif choice == '6':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1-6.")
                
        except KeyboardInterrupt:
            print("\n🛑 Exiting...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
