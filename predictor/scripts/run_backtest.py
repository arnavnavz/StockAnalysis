#!/usr/bin/env python3
"""Backtesting script for stock prediction models."""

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
from src.models.train import StockPredictor, train_with_walk_forward_validation
from src.models.backtest import BacktestEngine, run_comprehensive_backtest, create_backtest_report
from src.features.build import build_features_pipeline
from src.ingest.prices import ingest_sp500_data
from src.utils.io import load_data, save_data, create_directory_structure
from src.utils.time import get_trading_days_with_holidays


def main():
    """Main backtesting function."""
    parser = argparse.ArgumentParser(description='Run backtest for stock prediction models')
    parser.add_argument('--start-date', type=str, default='2020-01-01', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', type=str, default='2023-12-31', help='End date (YYYY-MM-DD)')
    parser.add_argument('--train-start', type=str, default='2020-01-01', help='Training start date')
    parser.add_argument('--train-end', type=str, default='2022-12-31', help='Training end date')
    parser.add_argument('--test-start', type=str, default='2023-01-01', help='Test start date')
    parser.add_argument('--test-end', type=str, default='2023-12-31', help='Test end date')
    parser.add_argument('--data-path', type=str, default='data/processed', help='Data directory path')
    parser.add_argument('--output-path', type=str, default='reports', help='Output directory path')
    parser.add_argument('--tickers', type=str, nargs='+', default=None, help='List of ticker symbols')
    parser.add_argument('--max-tickers', type=int, default=50, help='Maximum number of tickers to use')
    parser.add_argument('--retrain-freq', type=str, default='quarterly', help='Model retraining frequency')
    parser.add_argument('--initial-capital', type=float, default=1000000, help='Initial capital')
    parser.add_argument('--transaction-cost', type=float, default=10.0, help='Transaction cost in bps')
    parser.add_argument('--polygon-key', type=str, default=None, help='Polygon API key')
    parser.add_argument('--finnhub-key', type=str, default=None, help='Finnhub API key')
    parser.add_argument('--force-download', action='store_true', help='Force download of new data')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("STOCK PREDICTION BACKTEST")
    print("=" * 60)
    print(f"Start Date: {args.start_date}")
    print(f"End Date: {args.end_date}")
    print(f"Training Period: {args.train_start} to {args.train_end}")
    print(f"Test Period: {args.test_start} to {args.test_end}")
    print(f"Retrain Frequency: {args.retrain_freq}")
    print(f"Initial Capital: ${args.initial_capital:,.0f}")
    print(f"Transaction Cost: {args.transaction_cost} bps")
    print("=" * 60)
    
    # Create directories
    create_directory_structure('.')
    
    # Set up paths
    data_path = Path(args.data_path)
    output_path = Path(args.output_path)
    data_path.mkdir(parents=True, exist_ok=True)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Load or download price data
    price_file = data_path / f"prices_{args.start_date}_{args.end_date}.parquet"
    
    if not price_file.exists() or args.force_download:
        print("Downloading price data...")
        
        # Get tickers
        if args.tickers:
            tickers = args.tickers
        else:
            # Use a subset of S&P 500 for faster processing
            tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'BRK.B', 'UNH', 'JNJ',
                      'V', 'PG', 'JPM', 'HD', 'MA', 'DIS', 'PYPL', 'ADBE', 'CMCSA', 'NFLX',
                      'PFE', 'TMO', 'ABT', 'PEP', 'COST', 'MRK', 'ACN', 'CSCO', 'AVGO', 'TXN',
                      'QCOM', 'INTC', 'AMD', 'CRM', 'ORCL', 'IBM', 'NOW', 'SNOW', 'PLTR', 'ZM',
                      'UBER', 'LYFT', 'SQ', 'ROKU', 'SPOT', 'TWTR', 'SNAP', 'PINS', 'SHOP', 'CRWD']
        
        # Limit number of tickers
        tickers = tickers[:args.max_tickers]
        
        # Download data
        df_prices = ingest_sp500_data(
            start_date=args.start_date,
            end_date=args.end_date,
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
    features_file = data_path / f"features_{args.start_date}_{args.end_date}.parquet"
    
    if not features_file.exists() or args.force_download:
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
    
    # Prepare feature columns
    exclude_cols = ['y_dir', 'y_move', 'date', 'ticker']
    feature_cols = [col for col in df_features.columns if col not in exclude_cols and not col.startswith('y_')]
    
    print(f"Using {len(feature_cols)} features")
    
    # Run backtest
    print("Running backtest...")
    
    backtest_config = {
        'train_start': args.train_start,
        'train_end': args.train_end,
        'test_start': args.test_start,
        'test_end': args.test_end,
        'retrain_frequency': args.retrain_freq,
        'initial_capital': args.initial_capital,
        'transaction_cost_bps': args.transaction_cost
    }
    
    # Run comprehensive backtest
    results = run_comprehensive_backtest(
        df=df_features,
        feature_cols=feature_cols,
        config=backtest_config
    )
    
    # Generate report
    report_file = output_path / f"backtest_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    
    print("Generating backtest report...")
    html_report = create_backtest_report(results, str(report_file))
    
    # Print summary
    print("\n" + "=" * 60)
    print("BACKTEST SUMMARY")
    print("=" * 60)
    
    # Walk-forward results
    if 'walk_forward' in results and 'overall_metrics' in results['walk_forward']:
        metrics = results['walk_forward']['overall_metrics']
        print(f"AUC: {metrics.get('overall_auc', 0):.3f}")
        print(f"Accuracy: {metrics.get('overall_accuracy', 0):.3f}")
        print(f"MAE: {metrics.get('overall_mae', 0):.3f}")
        print(f"Total Predictions: {metrics.get('total_predictions', 0)}")
    
    # Single-period results
    if 'single_period' in results and 'metrics' in results['single_period']:
        metrics = results['single_period']['metrics']
        print(f"\nSingle Period Results:")
        print(f"AUC: {metrics.get('auc', 0):.3f}")
        print(f"Accuracy: {metrics.get('accuracy', 0):.3f}")
        print(f"MAE: {metrics.get('mae', 0):.3f}")
        print(f"Precision: {metrics.get('precision', 0):.3f}")
        print(f"Recall: {metrics.get('recall', 0):.3f}")
        print(f"F1 Score: {metrics.get('f1_score', 0):.3f}")
    
    print(f"\nReport saved to: {report_file}")
    print("=" * 60)
    
    # Save results
    results_file = output_path / f"backtest_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_data(results, str(results_file))
    
    print(f"Results saved to: {results_file}")


if __name__ == "__main__":
    main()
