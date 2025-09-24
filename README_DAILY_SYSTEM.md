# 🚀 Daily Stock Analysis System

## **Complete Automated Daily Stock Recommendations**

Your system now includes:
- **Daily automated analysis** of trending stocks
- **WSB (Wall Street Bets) chatter integration**
- **High-confidence picks** for serious trading
- **Risk warnings** for volatile stocks
- **Automatic results saving** (JSON + CSV)

---

## **📁 Files Created:**

### **Core Scripts:**
- `daily_automation.py` - Main daily analysis script
- `get_daily_recommendations.py` - Manual recommendations
- `get_enhanced_predictions.py` - Enhanced analysis with WSB
- `get_predictions.py` - Basic technical analysis

### **Setup Scripts:**
- `install_daily_scheduler.sh` - Install daily automation
- `setup_daily_scheduler.py` - Setup instructions

### **Results:**
- `daily_results/` - Daily recommendation files
- `daily_logs/` - System logs and debugging

---

## **🚀 How to Use:**

### **1. Manual Analysis (Any Time):**
```bash
# Get daily recommendations
python3 get_daily_recommendations.py

# Get enhanced analysis with WSB
python3 get_enhanced_predictions.py

# Get basic technical analysis
python3 get_predictions.py
```

### **2. Automated Daily Analysis:**
```bash
# Install daily scheduler
./install_daily_scheduler.sh

# Or manually add to crontab:
crontab -e
# Add this line:
0 9 * * * cd /Users/arnavchannahalli/Desktop/StockAnalysis && python3 /Users/arnavchannahalli/Desktop/StockAnalysis/daily_automation.py >> /Users/arnavchannahalli/Desktop/StockAnalysis/daily_logs.txt 2>&1
```

### **3. Check Results:**
```bash
# View today's results
ls daily_results/

# View CSV results
cat daily_results/recommendations_2025-09-23.csv

# View logs
cat daily_logs.txt
```

---

## **🎯 What You Get Daily:**

### **High-Confidence Picks:**
- Stocks with >80% confidence
- Multiple positive signals
- Serious trading opportunities

### **WSB Trending Stocks:**
- High Reddit buzz
- Meme stock potential
- High volatility warnings

### **Risk Warnings:**
- High WSB hype + Low confidence
- Avoid unless you understand risks
- Volatile trading conditions

---

## **📊 Analysis Features:**

### **Technical Analysis:**
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Momentum indicators

### **News Sentiment:**
- Financial news analysis
- Earnings, guidance, mergers
- Analyst ratings

### **Social Media:**
- Twitter/Reddit sentiment
- WSB chatter analysis
- Engagement metrics

### **Combined Scoring:**
- Weighted multi-factor analysis
- Confidence levels
- Risk assessment

---

## **⚙️ Customization:**

### **Change Analysis Time:**
```bash
# Edit crontab
crontab -e

# Change "0 9" to your preferred time
# 0 9 = 9:00 AM
# 0 18 = 6:00 PM
# 30 8 = 8:30 AM
```

### **Modify Stock Lists:**
Edit `daily_automation.py` line 45-50:
```python
popular_stocks = [
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'NFLX',
    # Add your preferred stocks here
]
```

### **Adjust Analysis Weights:**
Edit `daily_automation.py` line 85:
```python
total_score = (tech_score * 0.3) + (news_sentiment * 0.25) + (wsb_sentiment * 0.3) + (social_sentiment * 0.15)
```

---

## **🔧 Troubleshooting:**

### **Check if Scheduler is Running:**
```bash
# Check crontab
crontab -l

# Check logs
tail -f daily_logs.txt
```

### **Manual Execution:**
```bash
# Run analysis manually
python3 daily_automation.py
```

### **View Results:**
```bash
# Latest results
ls -la daily_results/

# View JSON results
cat daily_results/recommendations_2025-09-23.json
```

---

## **💡 Pro Tips:**

1. **Check results daily** at 9:00 AM
2. **Focus on high-confidence picks** for serious trading
3. **Use WSB trending stocks** with caution
4. **Avoid high-risk picks** unless you understand the risks
5. **Save results** for backtesting and analysis

---

## **🎯 Your Complete System:**

✅ **Daily automated analysis**  
✅ **WSB chatter integration**  
✅ **High-confidence picks**  
✅ **Risk warnings**  
✅ **Results saving**  
✅ **Easy customization**  

**Your stock analysis system is now fully automated!** 🚀
