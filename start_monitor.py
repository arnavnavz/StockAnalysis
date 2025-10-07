#!/usr/bin/env python3
"""
Startup script for Real-Time Stock Monitor
==========================================
Simple script to start the monitoring system
"""

import subprocess
import sys
import os

def main():
    print("🚀 Starting Real-Time Stock Monitor...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('realtime_monitor.py'):
        print("❌ Error: realtime_monitor.py not found!")
        print("Please run this script from the StockAnalysis directory.")
        sys.exit(1)
    
    if not os.path.exists('templates/dashboard.html'):
        print("❌ Error: Dashboard template not found!")
        print("Please make sure templates/dashboard.html exists.")
        sys.exit(1)
    
    print("✅ All files found!")
    print("🌐 Starting web server...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("⏹️  Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        # Start the real-time monitor
        subprocess.run([sys.executable, 'realtime_monitor.py'], check=True)
    except KeyboardInterrupt:
        print("\n⏹️ Monitor stopped by user")
    except Exception as e:
        print(f"❌ Error starting monitor: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
