"""Inference pipeline for stock prediction."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings("ignore", category=UserWarning)


class StockInference:
    """Stock prediction inference class."""
    
    def __init__(self, model_path: str = None):
        """
        Initialize inference pipeline.
        
        Args:
            model_path: Path to saved model file
        """
        self.model_path = model_path
        self.models_loaded = False
        self.dir_model = None
        self.reg_model = None
        self.scaler = None
        self.feature_importance = None
        self.config = None
        
        if model_path:
            self.load_models(model_path)
    
    def load_models(self, model_path: str):
        """Load trained models from disk."""
        try:
            import joblib
            model_data = joblib.load(model_path)
            
            self.dir_model = model_data['dir_model']
            self.reg_model = model_data['reg_model']
            self.scaler = model_data['scaler']
            self.feature_importance = model_data.get('feature_importance', {})
            self.config = model_data.get('config', {})
            self.models_loaded = True
            
            print(f"Models loaded successfully from {model_path}")
            
        except Exception as e:
            print(f"Error loading models: {e}")
            self.models_loaded = False
    
    def prepare_inference_data(self, df: pd.DataFrame, 
                             feature_cols: List[str],
                             target_date: str = None) -> pd.DataFrame:
        """
        Prepare data for inference.
        
        Args:
            df: DataFrame with features
            feature_cols: List of feature column names
            target_date: Target date for prediction (default: latest)
            
        Returns:
            Prepared DataFrame for inference
        """
        if target_date:
            # Filter to specific date
            df_filtered = df[df.index.get_level_values(0) == target_date]
        else:
            # Use latest date
            latest_date = df.index.get_level_values(0).max()
            df_filtered = df[df.index.get_level_values(0) == latest_date]
        
        if df_filtered.empty:
            raise ValueError("No data found for the specified date")
        
        # Select features
        X = df_filtered[feature_cols].copy()
        
        # Handle missing values
        X = X.fillna(X.median())
        
        # Handle infinite values
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.fillna(X.median())
        
        return X
    
    def predict_single_day(self, X: pd.DataFrame) -> pd.DataFrame:
        """
        Make predictions for a single day.
        
        Args:
            X: Feature matrix for the day
            
        Returns:
            DataFrame with predictions
        """
        if not self.models_loaded:
            raise ValueError("Models not loaded. Call load_models first.")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Make predictions
        prob_up = self.dir_model.predict(X_scaled)
        pred_move = self.reg_model.predict(X_scaled)
        
        # Calculate confidence
        confidence = np.abs(prob_up - 0.5) * 2
        
        # Create results DataFrame
        results = pd.DataFrame({
            'prob_up': prob_up,
            'pred_move_pct': pred_move,
            'confidence': confidence,
            'signal': np.where(
                prob_up >= 0.55, 'UP',
                np.where(prob_up <= 0.45, 'DOWN', 'ABSTAIN')
            )
        }, index=X.index)
        
        # Add metadata
        results['prediction_date'] = datetime.now().strftime('%Y-%m-%d')
        results['model_version'] = self.config.get('version', '1.0')
        
        return results
    
    def predict_with_confidence_intervals(self, X: pd.DataFrame, 
                                       n_bootstrap: int = 100) -> pd.DataFrame:
        """
        Make predictions with confidence intervals using bootstrap.
        
        Args:
            X: Feature matrix
            n_bootstrap: Number of bootstrap samples
            
        Returns:
            DataFrame with predictions and confidence intervals
        """
        if not self.models_loaded:
            raise ValueError("Models not loaded. Call load_models first.")
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Bootstrap predictions
        prob_up_samples = []
        pred_move_samples = []
        
        for _ in range(n_bootstrap):
            # Bootstrap sample
            sample_idx = np.random.choice(len(X_scaled), size=len(X_scaled), replace=True)
            X_bootstrap = X_scaled[sample_idx]
            
            # Predictions
            prob_up_sample = self.dir_model.predict(X_bootstrap)
            pred_move_sample = self.reg_model.predict(X_bootstrap)
            
            prob_up_samples.append(prob_up_sample)
            pred_move_samples.append(pred_move_sample)
        
        # Calculate statistics
        prob_up_samples = np.array(prob_up_samples)
        pred_move_samples = np.array(pred_move_samples)
        
        prob_up_mean = np.mean(prob_up_samples, axis=0)
        prob_up_std = np.std(prob_up_samples, axis=0)
        prob_up_lower = np.percentile(prob_up_samples, 2.5, axis=0)
        prob_up_upper = np.percentile(prob_up_samples, 97.5, axis=0)
        
        pred_move_mean = np.mean(pred_move_samples, axis=0)
        pred_move_std = np.std(pred_move_samples, axis=0)
        pred_move_lower = np.percentile(pred_move_samples, 2.5, axis=0)
        pred_move_upper = np.percentile(pred_move_samples, 97.5, axis=0)
        
        # Create results DataFrame
        results = pd.DataFrame({
            'prob_up': prob_up_mean,
            'prob_up_std': prob_up_std,
            'prob_up_lower': prob_up_lower,
            'prob_up_upper': prob_up_upper,
            'pred_move_pct': pred_move_mean,
            'pred_move_std': pred_move_std,
            'pred_move_lower': pred_move_lower,
            'pred_move_upper': pred_move_upper,
            'confidence': np.abs(prob_up_mean - 0.5) * 2,
            'signal': np.where(
                prob_up_mean >= 0.55, 'UP',
                np.where(prob_up_mean <= 0.45, 'DOWN', 'ABSTAIN')
            )
        }, index=X.index)
        
        return results
    
    def filter_high_confidence_predictions(self, predictions: pd.DataFrame,
                                         min_confidence: float = 0.6,
                                         max_positions: int = 50) -> pd.DataFrame:
        """
        Filter predictions to high-confidence signals only.
        
        Args:
            predictions: Predictions DataFrame
            min_confidence: Minimum confidence threshold
            max_positions: Maximum number of positions
            
        Returns:
            Filtered predictions DataFrame
        """
        # Filter by confidence
        high_conf = predictions[predictions['confidence'] >= min_confidence]
        
        # Filter out abstain signals
        signals = high_conf[high_conf['signal'] != 'ABSTAIN']
        
        # Sort by confidence and take top N
        top_signals = signals.sort_values('confidence', ascending=False).head(max_positions)
        
        return top_signals
    
    def generate_trading_signals(self, predictions: pd.DataFrame,
                                risk_config: Dict[str, Any] = None) -> pd.DataFrame:
        """
        Generate trading signals with risk management.
        
        Args:
            predictions: Predictions DataFrame
            risk_config: Risk management configuration
            
        Returns:
            Trading signals DataFrame
        """
        if risk_config is None:
            risk_config = {
                'min_confidence': 0.6,
                'max_positions': 50,
                'max_sector_weight': 0.3,
                'transaction_cost_bps': 10.0
            }
        
        # Filter high-confidence predictions
        signals = self.filter_high_confidence_predictions(
            predictions, 
            min_confidence=risk_config['min_confidence'],
            max_positions=risk_config['max_positions']
        )
        
        # Add position sizing
        signals['position_size'] = 1.0 / len(signals)  # Equal weight for now
        
        # Add transaction costs
        signals['transaction_cost'] = risk_config['transaction_cost_bps'] / 10000
        
        # Add expected return after costs
        signals['expected_return'] = signals['pred_move_pct'] - signals['transaction_cost']
        
        # Add risk metrics
        signals['risk_score'] = signals['pred_move_std'] if 'pred_move_std' in signals.columns else 0.0
        
        return signals
    
    def create_prediction_report(self, predictions: pd.DataFrame,
                               top_n: int = 10) -> Dict[str, Any]:
        """
        Create prediction report.
        
        Args:
            predictions: Predictions DataFrame
            top_n: Number of top predictions to highlight
            
        Returns:
            Report dictionary
        """
        # Basic statistics
        total_predictions = len(predictions)
        up_signals = len(predictions[predictions['signal'] == 'UP'])
        down_signals = len(predictions[predictions['signal'] == 'DOWN'])
        abstain_signals = len(predictions[predictions['signal'] == 'ABSTAIN'])
        
        # Top predictions
        top_predictions = predictions.nlargest(top_n, 'confidence')
        
        # Confidence distribution
        confidence_stats = {
            'mean': predictions['confidence'].mean(),
            'std': predictions['confidence'].std(),
            'min': predictions['confidence'].min(),
            'max': predictions['confidence'].max()
        }
        
        # Expected returns
        expected_returns = {
            'mean': predictions['pred_move_pct'].mean(),
            'std': predictions['pred_move_pct'].std(),
            'min': predictions['pred_move_pct'].min(),
            'max': predictions['pred_move_pct'].max()
        }
        
        report = {
            'summary': {
                'total_predictions': total_predictions,
                'up_signals': up_signals,
                'down_signals': down_signals,
                'abstain_signals': abstain_signals,
                'signal_rate': (up_signals + down_signals) / total_predictions if total_predictions > 0 else 0
            },
            'confidence_stats': confidence_stats,
            'expected_returns': expected_returns,
            'top_predictions': top_predictions.to_dict('records'),
            'prediction_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return report
    
    def save_predictions(self, predictions: pd.DataFrame, 
                        filepath: str, 
                        format: str = 'csv'):
        """
        Save predictions to file.
        
        Args:
            predictions: Predictions DataFrame
            filepath: Output file path
            format: Output format ('csv', 'parquet', 'json')
        """
        if format == 'csv':
            predictions.to_csv(filepath, index=True)
        elif format == 'parquet':
            predictions.to_parquet(filepath, index=True)
        elif format == 'json':
            predictions.to_json(filepath, orient='records', indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        print(f"Predictions saved to {filepath}")


def run_daily_inference(features_df: pd.DataFrame,
                       model_path: str,
                       output_path: str = None,
                       target_date: str = None) -> Dict[str, Any]:
    """
    Run daily inference pipeline.
    
    Args:
        features_df: Features DataFrame
        model_path: Path to trained model
        output_path: Output file path
        target_date: Target date for prediction
        
    Returns:
        Inference results dictionary
    """
    # Initialize inference
    inference = StockInference(model_path)
    
    if not inference.models_loaded:
        raise ValueError("Failed to load models")
    
    # Get feature columns (exclude targets and metadata)
    exclude_cols = ['y_dir', 'y_move', 'date', 'ticker']
    feature_cols = [col for col in features_df.columns if col not in exclude_cols and not col.startswith('y_')]
    
    # Prepare inference data
    X = inference.prepare_inference_data(features_df, feature_cols, target_date)
    
    # Make predictions
    predictions = inference.predict_single_day(X)
    
    # Generate trading signals
    signals = inference.generate_trading_signals(predictions)
    
    # Create report
    report = inference.create_prediction_report(predictions)
    
    # Save results
    if output_path:
        inference.save_predictions(predictions, output_path)
    
    results = {
        'predictions': predictions,
        'signals': signals,
        'report': report,
        'feature_cols': feature_cols,
        'inference_date': datetime.now().isoformat()
    }
    
    return results
