#!/usr/bin/env python3
"""Quick start script for the stock prediction system."""

import sys
import os
import argparse
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from config import *
from ingest.prices import ingest_sp500_data
from features.build import build_features_pipeline
from models.train import StockPredictor, train_with_walk_forward_validation
from models.backtest import run_comprehensive_backtest
from models.infer import StockInference
from utils.io import load_data, save_data, create_directory_structure


def main():
    """Quick start function."""
    parser = argparse.ArgumentParser(description='Quick start for stock prediction system')
    parser.add_argument('--tickers', type=str, nargs='+', 
                       default=['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA'],
                       help='List of ticker symbols')
    parser.add_argument('--start-date', type=str, default='2020-01-01', 
                       help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', type=str, default='2023-12-31', 
                       help='End date (YYYY-MM-DD)')
    parser.add_argument('--output-dir', type=str, default='quick_start_output',
                       help='Output directory')
    parser.add_argument('--polygon-key', type=str, default=None, 
                       help='Polygon API key')
    parser.add_argument('--finnhub-key', type=str, default=None, 
                       help='Finnhub API key')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("STOCK PREDICTION SYSTEM - QUICK START")
    print("=" * 60)
    print(f"Tickers: {args.tickers}")
    print(f"Date Range: {args.start_date} to {args.end_date}")
    print(f"Output Directory: {args.output_dir}")
    print("=" * 60)
    
    # Create directories
    create_directory_structure('.')
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Step 1: Download data
    print("\n1. Downloading price data...")
    df_prices = ingest_sp500_data(
        start_date=args.start_date,
        end_date=args.end_date,
        output_path=str(output_dir / 'prices.parquet'),
        polygon_api_key=args.polygon_key,
        finnhub_api_key=args.finnhub_key
    )
    
    if df_prices.empty:
        print("Error: No price data downloaded")
        return
    
    print(f"Downloaded price data: {df_prices.shape}")
    
    # Step 2: Build features
    print("\n2. Building features...")
    df_features = build_features_pipeline(
        df_prices=df_prices,
        output_path=str(output_dir / 'features.parquet')
    )
    
    if df_features.empty:
        print("Error: No features built")
        return
    
    print(f"Built features: {df_features.shape}")
    
    # Step 3: Train model
    print("\n3. Training model...")
    
    # Prepare feature columns
    exclude_cols = ['y_dir', 'y_move', 'date', 'ticker']
    feature_cols = [col for col in df_features.columns if col not in exclude_cols and not col.startswith('y_')]
    
    print(f"Using {len(feature_cols)} features")
    
    # Train with walk-forward validation
    results = train_with_walk_forward_validation(
        df=df_features,
        feature_cols=feature_cols,
        train_start='2020-01-01',
        train_end='2022-12-31',
        test_start='2023-01-01',
        test_end='2023-12-31'
    )
    
    print(f"Training completed!")
    print(f"Test AUC: {results['test_metrics']['auc']:.3f}")
    print(f"Test Accuracy: {results['test_metrics']['accuracy']:.3f}")
    print(f"Test MAE: {results['test_metrics']['mae']:.3f}")
    
    # Step 4: Run backtest
    print("\n4. Running backtest...")
    
    backtest_config = {
        'train_start': '2020-01-01',
        'train_end': '2022-12-31',
        'test_start': '2023-01-01',
        'test_end': '2023-12-31',
        'retrain_frequency': 'quarterly',
        'initial_capital': 1000000,
        'transaction_cost_bps': 10.0
    }
    
    backtest_results = run_comprehensive_backtest(
        df=df_features,
        feature_cols=feature_cols,
        config=backtest_config
    )
    
    print("Backtest completed!")
    
    # Step 5: Daily inference
    print("\n5. Running daily inference...")
    
    # Save model
    model_path = output_dir / 'model.joblib'
    results['train_results']['direction_model'].save_models(str(model_path))
    
    # Run inference
    inference_results = run_daily_inference(
        features_df=df_features,
        model_path=str(model_path),
        target_date='2023-12-31'
    )
    
    predictions = inference_results['predictions']
    signals = inference_results['signals']
    
    print(f"Generated {len(predictions)} predictions")
    print(f"Generated {len(signals)} trading signals")
    
    # Step 6: Save results
    print("\n6. Saving results...")
    
    # Save predictions
    save_data(predictions, str(output_dir / 'predictions.csv'))
    
    # Save signals
    save_data(signals, str(output_dir / 'signals.csv'))
    
    # Save backtest results
    save_data(backtest_results, str(output_dir / 'backtest_results.json'))
    
    # Step 7: Display summary
    print("\n" + "=" * 60)
    print("QUICK START SUMMARY")
    print("=" * 60)
    
    # Data summary
    print(f"Data Period: {args.start_date} to {args.end_date}")
    print(f"Tickers: {len(args.tickers)}")
    print(f"Price Data: {df_prices.shape}")
    print(f"Features: {df_features.shape}")
    
    # Model performance
    print(f"\nModel Performance:")
    print(f"  AUC: {results['test_metrics']['auc']:.3f}")
    print(f"  Accuracy: {results['test_metrics']['accuracy']:.3f}")
    print(f"  MAE: {results['test_metrics']['mae']:.3f}")
    
    # Predictions summary
    print(f"\nPredictions:")
    print(f"  Total: {len(predictions)}")
    print(f"  Up Signals: {len(predictions[predictions['signal'] == 'UP'])}")
    print(f"  Down Signals: {len(predictions[predictions['signal'] == 'DOWN'])}")
    print(f"  Abstain: {len(predictions[predictions['signal'] == 'ABSTAIN'])}")
    
    # Top signals
    if not signals.empty:
        print(f"\nTop 5 Signals:")
        top_signals = signals.sort_values('confidence', ascending=False).head(5)
        for idx, (_, signal) in enumerate(top_signals.iterrows(), 1):
            ticker = signal.name[1] if isinstance(signal.name, tuple) else signal.name
            print(f"  {idx}. {ticker:6s} | {signal['signal']:8s} | "
                  f"Conf: {signal['confidence']:.3f} | "
                  f"Move: {signal['pred_move_pct']:.2%}")
    
    print(f"\nResults saved to: {output_dir}")
    print("=" * 60)
    
    # Step 8: Next steps
    print("\nNEXT STEPS:")
    print("1. Review the results in the output directory")
    print("2. Run the backtest script for detailed analysis")
    print("3. Set up daily inference with cron job")
    print("4. Monitor model performance and retrain as needed")
    print("5. Implement risk management rules")
    print("6. Consider adding more data sources (news, social media)")
    
    print("\nQuick start completed successfully!")


if __name__ == "__main__":
    main()
