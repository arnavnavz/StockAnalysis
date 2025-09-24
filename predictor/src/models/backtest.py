"""Backtesting framework for stock prediction models."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import warnings
from sklearn.metrics import roc_auc_score, accuracy_score, mean_absolute_error

warnings.filterwarnings("ignore", category=UserWarning)


class BacktestEngine:
    """Backtesting engine for stock prediction models."""
    
    def __init__(self, initial_capital: float = 1000000, 
                 transaction_cost_bps: float = 10.0):
        """
        Initialize backtesting engine.
        
        Args:
            initial_capital: Starting capital
            transaction_cost_bps: Transaction cost in basis points
        """
        self.initial_capital = initial_capital
        self.transaction_cost_bps = transaction_cost_bps
        self.results = {}
        
    def calculate_returns(self, prices: pd.Series, positions: pd.Series) -> pd.Series:
        """
        Calculate portfolio returns from prices and positions.
        
        Args:
            prices: Price series
            positions: Position series (1 for long, -1 for short, 0 for no position)
            
        Returns:
            Return series
        """
        # Calculate price returns
        price_returns = prices.pct_change()
        
        # Calculate position returns (lagged by 1 day for realistic execution)
        position_returns = positions.shift(1) * price_returns
        
        # Apply transaction costs
        position_changes = positions.diff().abs()
        transaction_costs = position_changes * (self.transaction_cost_bps / 10000)
        
        # Net returns
        net_returns = position_returns - transaction_costs
        
        return net_returns
    
    def calculate_portfolio_metrics(self, returns: pd.Series) -> Dict[str, float]:
        """
        Calculate portfolio performance metrics.
        
        Args:
            returns: Return series
            
        Returns:
            Dictionary of performance metrics
        """
        # Basic metrics
        total_return = (1 + returns).prod() - 1
        annualized_return = (1 + returns).prod() ** (252 / len(returns)) - 1
        volatility = returns.std() * np.sqrt(252)
        
        # Risk metrics
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        # Downside deviation
        downside_returns = returns[returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252) if len(downside_returns) > 0 else 0
        sortino_ratio = annualized_return / downside_volatility if downside_volatility > 0 else 0
        
        # Maximum drawdown
        cumulative_returns = (1 + returns).cumprod()
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Hit rate
        hit_rate = (returns > 0).mean()
        
        # Calmar ratio
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'max_drawdown': max_drawdown,
            'hit_rate': hit_rate,
            'calmar_ratio': calmar_ratio
        }
    
    def run_walk_forward_backtest(self, df: pd.DataFrame, 
                                 feature_cols: List[str],
                                 train_start: str, train_end: str,
                                 test_start: str, test_end: str,
                                 retrain_frequency: str = 'quarterly') -> Dict[str, Any]:
        """
        Run walk-forward backtest.
        
        Args:
            df: Full dataset with features and targets
            feature_cols: List of feature column names
            train_start: Training start date
            train_end: Training end date
            test_start: Test start date
            test_end: Test end date
            retrain_frequency: Model retraining frequency
            
        Returns:
            Backtest results dictionary
        """
        from .train import StockPredictor
        
        # Initialize results
        all_predictions = []
        all_actuals = []
        portfolio_returns = []
        model_performance = []
        
        # Create date ranges for walk-forward
        train_start_date = pd.to_datetime(train_start)
        train_end_date = pd.to_datetime(train_end)
        test_start_date = pd.to_datetime(test_start)
        test_end_date = pd.to_datetime(test_end)
        
        # Generate retraining dates
        if retrain_frequency == 'monthly':
            retrain_dates = pd.date_range(train_start_date, test_end_date, freq='MS')
        elif retrain_frequency == 'quarterly':
            retrain_dates = pd.date_range(train_start_date, test_end_date, freq='QS')
        elif retrain_frequency == 'yearly':
            retrain_dates = pd.date_range(train_start_date, test_end_date, freq='YS')
        else:
            retrain_dates = [train_start_date]
        
        # Walk-forward validation
        for i, retrain_date in enumerate(retrain_dates):
            if retrain_date >= test_end_date:
                break
                
            print(f"Retraining at {retrain_date.strftime('%Y-%m-%d')}")
            
            # Define training period
            train_period_start = retrain_date - pd.DateOffset(months=24)  # 2 years lookback
            train_period_end = retrain_date
            
            # Define test period
            if i < len(retrain_dates) - 1:
                test_period_start = retrain_date
                test_period_end = retrain_dates[i + 1]
            else:
                test_period_start = retrain_date
                test_period_end = test_end_date
            
            # Filter data
            train_data = df[(df.index.get_level_values(0) >= train_period_start) & 
                          (df.index.get_level_values(0) <= train_period_end)]
            test_data = df[(df.index.get_level_values(0) >= test_period_start) & 
                          (df.index.get_level_values(0) <= test_period_end)]
            
            if train_data.empty or test_data.empty:
                continue
            
            # Train model
            predictor = StockPredictor()
            X_train = train_data[feature_cols]
            y_dir_train = train_data['y_dir']
            y_move_train = train_data['y_move']
            
            try:
                # Train ensemble
                train_results = predictor.train_ensemble(X_train, y_dir_train, y_move_train)
                
                # Test on out-of-sample data
                X_test = test_data[feature_cols]
                y_dir_test = test_data['y_dir']
                y_move_test = test_data['y_move']
                
                # Make predictions
                test_predictions = predictor.predict(X_test)
                
                # Calculate model performance
                auc = roc_auc_score(y_dir_test, test_predictions['prob_up'])
                accuracy = accuracy_score(y_dir_test, (test_predictions['prob_up'] > 0.5).astype(int))
                mae = mean_absolute_error(y_move_test, test_predictions['pred_move_pct'])
                
                model_performance.append({
                    'retrain_date': retrain_date,
                    'test_period_start': test_period_start,
                    'test_period_end': test_period_end,
                    'auc': auc,
                    'accuracy': accuracy,
                    'mae': mae,
                    'n_train': len(train_data),
                    'n_test': len(test_data)
                })
                
                # Store predictions and actuals
                test_predictions['actual_dir'] = y_dir_test
                test_predictions['actual_move'] = y_move_test
                test_predictions['retrain_date'] = retrain_date
                
                all_predictions.append(test_predictions)
                all_actuals.extend([y_dir_test, y_move_test])
                
                # Calculate portfolio returns (simplified)
                # In practice, you'd need actual price data for this
                portfolio_returns.extend([0.0] * len(test_data))  # Placeholder
                
            except Exception as e:
                print(f"Error in retraining at {retrain_date}: {e}")
                continue
        
        # Combine all predictions
        if all_predictions:
            combined_predictions = pd.concat(all_predictions)
        else:
            combined_predictions = pd.DataFrame()
        
        # Calculate overall performance
        if combined_predictions.empty:
            overall_metrics = {}
        else:
            overall_auc = roc_auc_score(combined_predictions['actual_dir'], combined_predictions['prob_up'])
            overall_accuracy = accuracy_score(combined_predictions['actual_dir'], 
                                            (combined_predictions['prob_up'] > 0.5).astype(int))
            overall_mae = mean_absolute_error(combined_predictions['actual_move'], 
                                            combined_predictions['pred_move_pct'])
            
            overall_metrics = {
                'overall_auc': overall_auc,
                'overall_accuracy': overall_accuracy,
                'overall_mae': overall_mae,
                'total_predictions': len(combined_predictions)
            }
        
        # Portfolio metrics (placeholder)
        portfolio_metrics = {
            'total_return': 0.0,
            'sharpe_ratio': 0.0,
            'max_drawdown': 0.0,
            'hit_rate': 0.0
        }
        
        results = {
            'predictions': combined_predictions,
            'model_performance': model_performance,
            'overall_metrics': overall_metrics,
            'portfolio_metrics': portfolio_metrics,
            'backtest_period': {
                'train_start': train_start,
                'train_end': train_end,
                'test_start': test_start,
                'test_end': test_end
            }
        }
        
        return results
    
    def run_single_period_backtest(self, df: pd.DataFrame,
                                  feature_cols: List[str],
                                  train_start: str, train_end: str,
                                  test_start: str, test_end: str) -> Dict[str, Any]:
        """
        Run single-period backtest.
        
        Args:
            df: Full dataset with features and targets
            feature_cols: List of feature column names
            train_start: Training start date
            train_end: Training end date
            test_start: Test start date
            test_end: Test end date
            
        Returns:
            Backtest results dictionary
        """
        from .train import StockPredictor
        
        # Filter data
        train_data = df[(df.index.get_level_values(0) >= train_start) & 
                       (df.index.get_level_values(0) <= train_end)]
        test_data = df[(df.index.get_level_values(0) >= test_start) & 
                      (df.index.get_level_values(0) <= test_end)]
        
        if train_data.empty or test_data.empty:
            raise ValueError("No data found for the specified periods")
        
        # Train model
        predictor = StockPredictor()
        X_train = train_data[feature_cols]
        y_dir_train = train_data['y_dir']
        y_move_train = train_data['y_move']
        
        # Train ensemble
        train_results = predictor.train_ensemble(X_train, y_dir_train, y_move_train)
        
        # Test on out-of-sample data
        X_test = test_data[feature_cols]
        y_dir_test = test_data['y_dir']
        y_move_test = test_data['y_move']
        
        # Make predictions
        test_predictions = predictor.predict(X_test)
        
        # Calculate performance metrics
        auc = roc_auc_score(y_dir_test, test_predictions['prob_up'])
        accuracy = accuracy_score(y_dir_test, (test_predictions['prob_up'] > 0.5).astype(int))
        mae = mean_absolute_error(y_move_test, test_predictions['pred_move_pct'])
        
        # Calculate additional metrics
        precision = ((test_predictions['prob_up'] > 0.5) & (y_dir_test == 1)).sum() / (test_predictions['prob_up'] > 0.5).sum()
        recall = ((test_predictions['prob_up'] > 0.5) & (y_dir_test == 1)).sum() / (y_dir_test == 1).sum()
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        results = {
            'predictions': test_predictions,
            'actual_dir': y_dir_test,
            'actual_move': y_move_test,
            'metrics': {
                'auc': auc,
                'accuracy': accuracy,
                'mae': mae,
                'precision': precision,
                'recall': recall,
                'f1_score': f1_score
            },
            'train_results': train_results,
            'backtest_period': {
                'train_start': train_start,
                'train_end': train_end,
                'test_start': test_start,
                'test_end': test_end
            }
        }
        
        return results


def create_backtest_report(results: Dict[str, Any], 
                          output_path: str = None) -> str:
    """
    Create HTML backtest report.
    
    Args:
        results: Backtest results dictionary
        output_path: Output file path
        
    Returns:
        HTML report string
    """
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    
    # Extract data
    predictions = results.get('predictions', pd.DataFrame())
    metrics = results.get('metrics', {})
    overall_metrics = results.get('overall_metrics', {})
    model_performance = results.get('model_performance', [])
    
    # Create HTML report
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Stock Prediction Backtest Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
            .metrics {{ display: flex; flex-wrap: wrap; gap: 20px; margin: 20px 0; }}
            .metric-card {{ background-color: #f9f9f9; padding: 15px; border-radius: 5px; min-width: 200px; }}
            .metric-value {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
            .metric-label {{ font-size: 14px; color: #7f8c8d; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Stock Prediction Backtest Report</h1>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="metrics">
            <div class="metric-card">
                <div class="metric-value">{metrics.get('auc', 0):.3f}</div>
                <div class="metric-label">AUC</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics.get('accuracy', 0):.3f}</div>
                <div class="metric-label">Accuracy</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics.get('mae', 0):.3f}</div>
                <div class="metric-label">MAE</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics.get('precision', 0):.3f}</div>
                <div class="metric-label">Precision</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics.get('recall', 0):.3f}</div>
                <div class="metric-label">Recall</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics.get('f1_score', 0):.3f}</div>
                <div class="metric-label">F1 Score</div>
            </div>
        </div>
        
        <h2>Model Performance Over Time</h2>
        <table>
            <tr>
                <th>Retrain Date</th>
                <th>Test Period</th>
                <th>AUC</th>
                <th>Accuracy</th>
                <th>MAE</th>
                <th>N Train</th>
                <th>N Test</th>
            </tr>
    """
    
    # Add model performance rows
    for perf in model_performance:
        html_content += f"""
            <tr>
                <td>{perf.get('retrain_date', 'N/A')}</td>
                <td>{perf.get('test_period_start', 'N/A')} to {perf.get('test_period_end', 'N/A')}</td>
                <td>{perf.get('auc', 0):.3f}</td>
                <td>{perf.get('accuracy', 0):.3f}</td>
                <td>{perf.get('mae', 0):.3f}</td>
                <td>{perf.get('n_train', 0)}</td>
                <td>{perf.get('n_test', 0)}</td>
            </tr>
        """
    
    html_content += """
        </table>
        
        <h2>Prediction Distribution</h2>
        <p>Distribution of predicted probabilities and actual outcomes.</p>
        
        <h2>Feature Importance</h2>
        <p>Most important features for model predictions.</p>
        
        <h2>Recommendations</h2>
        <ul>
            <li>Monitor model performance regularly</li>
            <li>Retrain models with new data</li>
            <li>Consider ensemble methods for improved stability</li>
            <li>Implement risk management rules</li>
        </ul>
    </body>
    </html>
    """
    
    # Save report if output path provided
    if output_path:
        with open(output_path, 'w') as f:
            f.write(html_content)
        print(f"Backtest report saved to {output_path}")
    
    return html_content


def run_comprehensive_backtest(df: pd.DataFrame,
                             feature_cols: List[str],
                             config: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Run comprehensive backtest with multiple validation methods.
    
    Args:
        df: Full dataset with features and targets
        feature_cols: List of feature column names
        config: Backtest configuration
        
    Returns:
        Comprehensive backtest results
    """
    if config is None:
        config = {
            'train_start': '2020-01-01',
            'train_end': '2022-12-31',
            'test_start': '2023-01-01',
            'test_end': '2023-12-31',
            'retrain_frequency': 'quarterly'
        }
    
    # Initialize backtest engine
    backtest_engine = BacktestEngine()
    
    # Run walk-forward backtest
    print("Running walk-forward backtest...")
    walk_forward_results = backtest_engine.run_walk_forward_backtest(
        df, feature_cols,
        config['train_start'], config['train_end'],
        config['test_start'], config['test_end'],
        config['retrain_frequency']
    )
    
    # Run single-period backtest for comparison
    print("Running single-period backtest...")
    single_period_results = backtest_engine.run_single_period_backtest(
        df, feature_cols,
        config['train_start'], config['train_end'],
        config['test_start'], config['test_end']
    )
    
    # Combine results
    comprehensive_results = {
        'walk_forward': walk_forward_results,
        'single_period': single_period_results,
        'config': config,
        'backtest_date': datetime.now().isoformat()
    }
    
    return comprehensive_results
