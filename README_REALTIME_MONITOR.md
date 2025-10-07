# 🚀 Real-Time Stock Monitor

A comprehensive real-time stock monitoring system that scans every 5 minutes, tracks momentum, social sentiment, and technical factors to generate buy/sell signals.

## ✨ Features

### 📊 **Real-Time Monitoring**
- **5-minute automatic scans** of all tracked stocks
- **Live price updates** with change percentages
- **Volume analysis** and momentum tracking
- **Technical indicator calculations** (RSI, MACD, Bollinger Bands)

### 🎯 **Smart Signals**
- **Automated buy/sell recommendations** with confidence levels
- **Multi-factor analysis** combining technical, momentum, and sentiment
- **Real-time alerts** for high-confidence opportunities
- **Signal strength scoring** based on multiple indicators

### 🌐 **Web Dashboard**
- **Beautiful, responsive interface** with real-time updates
- **Stock cards** showing price, change, and recommendations
- **Alert system** with timestamped notifications
- **Manual scan** and monitoring controls

### 📈 **Technical Analysis**
- **RSI (Relative Strength Index)** - Overbought/oversold conditions
- **MACD** - Momentum and trend analysis
- **Bollinger Bands** - Volatility and price extremes
- **Volume Analysis** - Volume spikes and confirmation
- **Momentum Tracking** - 5-day, 10-day, 20-day momentum

### 🗣️ **Social Sentiment**
- **Reddit sentiment analysis** (simulated with real data)
- **Social media mentions** tracking
- **Sentiment scoring** integrated into recommendations

## 🚀 Quick Start

### 1. **Start the Monitor**
```bash
python3 start_monitor.py
```

### 2. **Open Dashboard**
Navigate to: **http://localhost:5000**

### 3. **Start Monitoring**
Click the **"Start Monitoring"** button to begin real-time scans

## 📊 Dashboard Features

### **Stock Analysis Grid**
- **Real-time price updates** with change percentages
- **Color-coded recommendations**: Green (BUY), Red (SELL), Gray (HOLD)
- **Confidence levels** for each recommendation
- **Technical indicators** display (RSI, Volume, Momentum, Sentiment)

### **Alert System**
- **High-confidence alerts** for STRONG BUY/SELL signals
- **Timestamped notifications** with reasoning
- **Real-time updates** as new alerts are generated

### **Controls**
- **Start/Stop Monitoring** - Control the 5-minute scan cycle
- **Manual Scan** - Trigger immediate analysis
- **Status Indicator** - Shows if monitoring is active

## 🎯 Signal Generation

### **Buy Signals** (Bullish)
- RSI < 30 (oversold)
- MACD bullish crossover
- Price below Bollinger lower band
- High volume confirmation
- Positive momentum
- Positive social sentiment

### **Sell Signals** (Bearish)
- RSI > 70 (overbought)
- MACD bearish crossover
- Price above Bollinger upper band
- High volume selling
- Negative momentum
- Negative social sentiment

### **Confidence Levels**
- **90%+**: STRONG BUY/SELL (4+ signal alignment)
- **80%+**: BUY/SELL (2+ signal alignment)
- **<80%**: HOLD (mixed signals)

## 📈 Tracked Stocks

**Current Portfolio:**
- AAPL, MSFT, GOOGL, TSLA, NVDA
- AMZN, META, ORCL, PLTR, SOFI
- HOOD, RBLX, COIN, MSTR, RIOT

**Customizable:** Edit the `stocks` list in `realtime_monitor.py` to track different stocks.

## 🔧 Technical Details

### **Data Sources**
- **Yahoo Finance** - Real-time price data
- **Reddit API** - Social sentiment (configurable)
- **Technical Analysis** - Custom calculations

### **Scan Frequency**
- **Every 5 minutes** during active monitoring
- **Manual scans** available on demand
- **Real-time updates** in dashboard

### **Performance**
- **Lightweight** - Minimal resource usage
- **Scalable** - Easy to add more stocks
- **Reliable** - Error handling and recovery

## 🛠️ Configuration

### **Environment Variables**
Create a `.env` file with:
```
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_secret
REDDIT_USER_AGENT=your_user_agent
```

### **Customization**
- **Stock List**: Edit `self.stocks` in `realtime_monitor.py`
- **Scan Frequency**: Change `time.sleep(300)` to desired seconds
- **Signal Thresholds**: Modify signal generation logic
- **UI Styling**: Edit `templates/dashboard.html`

## 📱 API Endpoints

- **GET /api/data** - Current stock data
- **GET /api/alerts** - Recent alerts
- **POST /api/scan** - Manual scan
- **POST /api/start** - Start monitoring
- **POST /api/stop** - Stop monitoring

## 🚨 Alerts

### **Alert Criteria**
- **STRONG BUY/SELL** recommendations
- **80%+ confidence** levels
- **Multiple signal alignment**

### **Alert Information**
- **Timestamp** of alert generation
- **Stock ticker** and current price
- **Recommendation** and confidence
- **Detailed reasoning** for the signal

## 💡 Usage Tips

### **Day Trading**
- **Watch for momentum** changes in real-time
- **Volume spikes** often precede big moves
- **RSI extremes** provide entry/exit points

### **Swing Trading**
- **MACD crossovers** indicate trend changes
- **Bollinger Band** bounces for mean reversion
- **Social sentiment** for contrarian plays

### **Risk Management**
- **Never rely on single signals** - look for confirmation
- **Use confidence levels** to size positions
- **Set stop losses** based on technical levels

## 🔮 Future Enhancements

- **Options data** integration
- **Earnings calendar** alerts
- **Sector rotation** analysis
- **Portfolio tracking** and P&L
- **Mobile app** version
- **Email/SMS** notifications
- **Advanced charting** with Plotly
- **Backtesting** capabilities

## 🆘 Troubleshooting

### **Common Issues**
1. **"No data available"** - Check internet connection
2. **"Monitoring stopped"** - Click "Start Monitoring"
3. **Slow updates** - Check system resources
4. **Missing stocks** - Verify ticker symbols

### **Support**
- Check the console output for error messages
- Ensure all dependencies are installed
- Verify API keys are configured correctly

## 🎉 Success!

You now have a professional-grade real-time stock monitoring system! 

**Key Benefits:**
- ✅ **Automated scanning** every 5 minutes
- ✅ **Multi-factor analysis** for better signals
- ✅ **Beautiful web interface** for easy monitoring
- ✅ **Real-time alerts** for opportunities
- ✅ **Professional-grade** technical analysis

**Start monitoring and never miss a trading opportunity again!** 🚀📈
