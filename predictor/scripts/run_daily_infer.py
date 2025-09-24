#!/usr/bin/env python3
"""Daily inference script for stock prediction models."""

import sys
import os
import argparse
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from src.config import *
from src.models.infer import StockInference, run_daily_inference
from src.features.build import build_features_pipeline
from src.ingest.prices import ingest_sp500_data
from src.utils.io import load_data, save_data, get_latest_file
from src.utils.time import get_previous_market_close, is_market_open


def main():
    """Main daily inference function."""
    parser = argparse.ArgumentParser(description='Run daily inference for stock prediction')
    parser.add_argument('--model-path', type=str, required=True, help='Path to trained model')
    parser.add_argument('--data-path', type=str, default='data/processed', help='Data directory path')
    parser.add_argument('--output-path', type=str, default='predictions', help='Output directory path')
    parser.add_argument('--target-date', type=str, default=None, help='Target date (YYYY-MM-DD)')
    parser.add_argument('--tickers', type=str, nargs='+', default=None, help='List of ticker symbols')
    parser.add_argument('--max-tickers', type=int, default=50, help='Maximum number of tickers to use')
    parser.add_argument('--min-confidence', type=float, default=0.6, help='Minimum confidence threshold')
    parser.add_argument('--max-positions', type=int, default=20, help='Maximum number of positions')
    parser.add_argument('--polygon-key', type=str, default=None, help='Polygon API key')
    parser.add_argument('--finnhub-key', type=str, default=None, help='Finnhub API key')
    parser.add_argument('--slack-webhook', type=str, default=None, help='Slack webhook URL')
    parser.add_argument('--telegram-token', type=str, default=None, help='Telegram bot token')
    parser.add_argument('--telegram-chat-id', type=str, default=None, help='Telegram chat ID')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("DAILY STOCK PREDICTION INFERENCE")
    print("=" * 60)
    print(f"Model Path: {args.model_path}")
    print(f"Target Date: {args.target_date or 'Latest'}")
    print(f"Min Confidence: {args.min_confidence}")
    print(f"Max Positions: {args.max_positions}")
    print("=" * 60)
    
    # Create directories
    output_path = Path(args.output_path)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Determine target date
    if args.target_date:
        target_date = pd.Timestamp(args.target_date)
    else:
        target_date = pd.Timestamp.now().date()
    
    print(f"Running inference for {target_date}")
    
    # Load or download latest price data
    data_path = Path(args.data_path)
    data_path.mkdir(parents=True, exist_ok=True)
    
    # Get date range for data
    start_date = (target_date - timedelta(days=30)).strftime('%Y-%m-%d')
    end_date = target_date.strftime('%Y-%m-%d')
    
    price_file = data_path / f"prices_{start_date}_{end_date}.parquet"
    
    if not price_file.exists():
        print("Downloading latest price data...")
        
        # Get tickers
        if args.tickers:
            tickers = args.tickers
        else:
            # Use a subset of popular tickers
            tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'BRK.B', 'UNH', 'JNJ',
                      'V', 'PG', 'JPM', 'HD', 'MA', 'DIS', 'PYPL', 'ADBE', 'CMCSA', 'NFLX',
                      'PFE', 'TMO', 'ABT', 'PEP', 'COST', 'MRK', 'ACN', 'CSCO', 'AVGO', 'TXN',
                      'QCOM', 'INTC', 'AMD', 'CRM', 'ORCL', 'IBM', 'NOW', 'SNOW', 'PLTR', 'ZM',
                      'UBER', 'LYFT', 'SQ', 'ROKU', 'SPOT', 'TWTR', 'SNAP', 'PINS', 'SHOP', 'CRWD']
        
        # Limit number of tickers
        tickers = tickers[:args.max_tickers]
        
        # Download data
        df_prices = ingest_sp500_data(
            start_date=start_date,
            end_date=end_date,
            output_path=str(price_file),
            polygon_api_key=args.polygon_key,
            finnhub_api_key=args.finnhub_key
        )
        
        if df_prices.empty:
            print("Error: No price data downloaded")
            return
        
        print(f"Downloaded price data: {df_prices.shape}")
    else:
        print("Loading existing price data...")
        df_prices = load_data(str(price_file))
        print(f"Loaded price data: {df_prices.shape}")
    
    # Build features
    features_file = data_path / f"features_{start_date}_{end_date}.parquet"
    
    if not features_file.exists():
        print("Building features...")
        
        # Build comprehensive features
        df_features = build_features_pipeline(
            df_prices=df_prices,
            output_path=str(features_file)
        )
        
        if df_features.empty:
            print("Error: No features built")
            return
        
        print(f"Built features: {df_features.shape}")
    else:
        print("Loading existing features...")
        df_features = load_data(str(features_file))
        print(f"Loaded features: {df_features.shape}")
    
    # Run inference
    print("Running inference...")
    
    try:
        results = run_daily_inference(
            features_df=df_features,
            model_path=args.model_path,
            target_date=target_date.strftime('%Y-%m-%d')
        )
        
        predictions = results['predictions']
        signals = results['signals']
        report = results['report']
        
        print(f"Generated {len(predictions)} predictions")
        print(f"Generated {len(signals)} trading signals")
        
    except Exception as e:
        print(f"Error running inference: {e}")
        return
    
    # Filter high-confidence signals
    high_conf_signals = signals[signals['confidence'] >= args.min_confidence]
    high_conf_signals = high_conf_signals.head(args.max_positions)
    
    print(f"High-confidence signals: {len(high_conf_signals)}")
    
    # Save predictions
    predictions_file = output_path / f"predictions_{target_date.strftime('%Y%m%d')}.csv"
    save_data(predictions, str(predictions_file))
    
    # Save signals
    signals_file = output_path / f"signals_{target_date.strftime('%Y%m%d')}.csv"
    save_data(high_conf_signals, str(signals_file))
    
    # Print top signals
    print("\n" + "=" * 60)
    print("TOP TRADING SIGNALS")
    print("=" * 60)
    
    if not high_conf_signals.empty:
        for idx, (_, signal) in enumerate(high_conf_signals.iterrows(), 1):
            ticker = signal.name[1] if isinstance(signal.name, tuple) else signal.name
            print(f"{idx:2d}. {ticker:6s} | {signal['signal']:8s} | "
                  f"Conf: {signal['confidence']:.3f} | "
                  f"Move: {signal['pred_move_pct']:.2%} | "
                  f"Pos: {signal.get('position_size', 0):.3f}")
    else:
        print("No high-confidence signals found")
    
    # Generate summary report
    print("\n" + "=" * 60)
    print("INFERENCE SUMMARY")
    print("=" * 60)
    print(f"Total Predictions: {len(predictions)}")
    print(f"Up Signals: {len(predictions[predictions['signal'] == 'UP'])}")
    print(f"Down Signals: {len(predictions[predictions['signal'] == 'DOWN'])}")
    print(f"Abstain Signals: {len(predictions[predictions['signal'] == 'ABSTAIN'])}")
    print(f"High-Confidence Signals: {len(high_conf_signals)}")
    print(f"Average Confidence: {predictions['confidence'].mean():.3f}")
    print(f"Average Expected Move: {predictions['pred_move_pct'].mean():.3f}")
    
    # Send notifications
    if args.slack_webhook or args.telegram_token:
        send_notifications(
            signals=high_conf_signals,
            report=report,
            slack_webhook=args.slack_webhook,
            telegram_token=args.telegram_token,
            telegram_chat_id=args.telegram_chat_id
        )
    
    print(f"\nPredictions saved to: {predictions_file}")
    print(f"Signals saved to: {signals_file}")
    print("=" * 60)


def send_notifications(signals: pd.DataFrame, report: dict,
                      slack_webhook: str = None,
                      telegram_token: str = None,
                      telegram_chat_id: str = None):
    """Send notifications via Slack or Telegram."""
    
    # Prepare message
    message = f"📈 Stock Prediction Signals - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
    
    if not signals.empty:
        message += f"Found {len(signals)} high-confidence signals:\n\n"
        
        for idx, (_, signal) in enumerate(signals.head(10).iterrows(), 1):
            ticker = signal.name[1] if isinstance(signal.name, tuple) else signal.name
            message += f"{idx}. {ticker} | {signal['signal']} | "
            message += f"Conf: {signal['confidence']:.1%} | "
            message += f"Move: {signal['pred_move_pct']:.1%}\n"
    else:
        message += "No high-confidence signals found today.\n"
    
    message += f"\nTotal predictions: {report['summary']['total_predictions']}\n"
    message += f"Signal rate: {report['summary']['signal_rate']:.1%}\n"
    
    # Send Slack notification
    if slack_webhook:
        try:
            import requests
            payload = {"text": message}
            response = requests.post(slack_webhook, json=payload)
            if response.status_code == 200:
                print("Slack notification sent")
            else:
                print(f"Failed to send Slack notification: {response.status_code}")
        except Exception as e:
            print(f"Error sending Slack notification: {e}")
    
    # Send Telegram notification
    if telegram_token and telegram_chat_id:
        try:
            import requests
            url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
            payload = {
                "chat_id": telegram_chat_id,
                "text": message,
                "parse_mode": "Markdown"
            }
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                print("Telegram notification sent")
            else:
                print(f"Failed to send Telegram notification: {response.status_code}")
        except Exception as e:
            print(f"Error sending Telegram notification: {e}")


if __name__ == "__main__":
    main()
