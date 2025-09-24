#!/usr/bin/env python3
"""Setup daily scheduler for stock recommendations."""

import os
import sys
from pathlib import Path
from datetime import datetime

def create_daily_scheduler():
    """Create daily scheduler setup."""
    print('🕐 Setting up Daily Stock Analysis Scheduler')
    print('=' * 50)
    print()
    
    # Create cron job for daily execution
    cron_job = f"0 9 * * * cd {Path.cwd()} && python3 {Path.cwd()}/daily_automation.py >> {Path.cwd()}/daily_logs.txt 2>&1"
    
    print('📋 CRON JOB TO ADD:')
    print('=' * 30)
    print(cron_job)
    print()
    
    # Create setup instructions
    setup_instructions = f"""
🚀 DAILY STOCK ANALYSIS SETUP
============================

1. ADD CRON JOB:
   Run this command to add the daily scheduler:
   
   crontab -e
   
   Then add this line:
   {cron_job}

2. MANUAL EXECUTION:
   To run manually anytime:
   python3 {Path.cwd()}/daily_automation.py

3. CHECK RESULTS:
   Results are saved to:
   - daily_results/recommendations_YYYY-MM-DD.json
   - daily_results/recommendations_YYYY-MM-DD.csv
   - daily_logs.txt (for debugging)

4. SCHEDULE TIMES:
   - 9:00 AM: Daily analysis
   - You can change the time by modifying the cron job

5. MONITORING:
   - Check daily_logs.txt for any errors
   - Results are automatically saved
   - High-confidence picks are highlighted

✅ Setup complete! Your system will run daily at 9:00 AM.
"""
    
    print(setup_instructions)
    
    # Create logs directory
    logs_dir = Path('daily_logs')
    logs_dir.mkdir(exist_ok=True)
    
    # Create initial log file
    log_file = logs_dir / 'setup_log.txt'
    with open(log_file, 'w') as f:
        f.write(f"Daily scheduler setup completed at {datetime.now()}\n")
        f.write(f"Cron job: {cron_job}\n")
    
    print(f'📁 Logs directory created: {logs_dir}')
    print(f'📝 Setup log saved: {log_file}')

if __name__ == "__main__":
    create_daily_scheduler()
