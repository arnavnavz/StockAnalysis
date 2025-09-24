#!/bin/bash
# Install daily scheduler for stock analysis

echo "🕐 Installing Daily Stock Analysis Scheduler"
echo "=============================================="
echo

# Get current directory
CURRENT_DIR=$(pwd)

# Create cron job
CRON_JOB="0 9 * * * cd $CURRENT_DIR && python3 $CURRENT_DIR/daily_automation.py >> $CURRENT_DIR/daily_logs.txt 2>&1"

echo "📋 Adding cron job..."
echo "Cron job: $CRON_JOB"
echo

# Add to crontab
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ Daily scheduler installed!"
echo
echo "📅 Schedule: Every day at 9:00 AM"
echo "📁 Results: daily_results/"
echo "📝 Logs: daily_logs.txt"
echo
echo "🔧 To modify schedule: crontab -e"
echo "🛑 To remove: crontab -e (delete the line)"
echo
echo "✅ Setup complete! Your system will run daily at 9:00 AM."
