"""Model training for stock prediction."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import lightgbm as lgb
from sklearn.model_selection import TimeSeriesSplit, GroupKFold
from sklearn.metrics import (
    roc_auc_score, accuracy_score, mean_absolute_error, 
    mean_squared_error, r2_score, classification_report
)
from sklearn.preprocessing import StandardScaler
import joblib
import warnings
from datetime import datetime

warnings.filterwarnings("ignore", category=UserWarning)


class StockPredictor:
    """Main stock prediction model class."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the predictor with configuration."""
        self.config = config or {}
        self.dir_model = None
        self.reg_model = None
        self.scaler = StandardScaler()
        self.feature_importance = {}
        self.training_history = []
        
    def prepare_features(self, df: pd.DataFrame, 
                        feature_cols: List[str] = None) -> Tuple[pd.DataFrame, List[str]]:
        """
        Prepare features for training.
        
        Args:
            df: DataFrame with features and targets
            feature_cols: List of feature column names
            
        Returns:
            Tuple of (features DataFrame, feature names)
        """
        if feature_cols is None:
            # Auto-detect feature columns (exclude targets and metadata)
            exclude_cols = ['y_dir', 'y_move', 'date', 'ticker', 'y_dir_strong', 'y_dir_weak']
            feature_cols = [col for col in df.columns if col not in exclude_cols and not col.startswith('y_')]
        
        # Select features
        X = df[feature_cols].copy()
        
        # Handle missing values
        X = X.fillna(X.median())
        
        # Handle infinite values
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.fillna(X.median())
        
        return X, feature_cols
    
    def train_direction_model(self, X: pd.DataFrame, y: pd.Series, 
                            validation_split: float = 0.2) -> Dict[str, Any]:
        """
        Train direction prediction model (binary classification).
        
        Args:
            X: Feature matrix
            y: Target vector (binary)
            validation_split: Fraction for validation
            
        Returns:
            Training results dictionary
        """
        # Split data
        split_idx = int(len(X) * (1 - validation_split))
        X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_val = y.iloc[:split_idx], y.iloc[split_idx:]
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        
        # LightGBM parameters
        lgb_params = {
            'objective': 'binary',
            'metric': 'binary_logloss',
            'boosting_type': 'gbdt',
            'num_leaves': 64,
            'learning_rate': 0.02,
            'feature_fraction': 0.8,
            'bagging_fraction': 0.8,
            'bagging_freq': 5,
            'verbose': -1,
            'random_state': 42
        }
        
        # Create datasets
        train_data = lgb.Dataset(X_train_scaled, label=y_train)
        val_data = lgb.Dataset(X_val_scaled, label=y_val, reference=train_data)
        
        # Train model
        self.dir_model = lgb.train(
            lgb_params,
            train_data,
            valid_sets=[val_data],
            num_boost_round=800,
            callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)]
        )
        
        # Make predictions
        y_pred_proba = self.dir_model.predict(X_val_scaled)
        y_pred = (y_pred_proba > 0.5).astype(int)
        
        # Calculate metrics
        auc = roc_auc_score(y_val, y_pred_proba)
        accuracy = accuracy_score(y_val, y_pred)
        
        # Feature importance
        feature_importance = dict(zip(X.columns, self.dir_model.feature_importance()))
        
        results = {
            'model': self.dir_model,
            'auc': auc,
            'accuracy': accuracy,
            'feature_importance': feature_importance,
            'predictions': y_pred_proba,
            'actual': y_val
        }
        
        return results
    
    def train_magnitude_model(self, X: pd.DataFrame, y: pd.Series,
                            validation_split: float = 0.2) -> Dict[str, Any]:
        """
        Train magnitude prediction model (regression).
        
        Args:
            X: Feature matrix
            y: Target vector (continuous)
            validation_split: Fraction for validation
            
        Returns:
            Training results dictionary
        """
        # Split data
        split_idx = int(len(X) * (1 - validation_split))
        X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
        y_train, y_val = y.iloc[:split_idx], y.iloc[split_idx:]
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        
        # LightGBM parameters for regression
        lgb_params = {
            'objective': 'regression',
            'metric': 'rmse',
            'boosting_type': 'gbdt',
            'num_leaves': 64,
            'learning_rate': 0.02,
            'feature_fraction': 0.8,
            'bagging_fraction': 0.8,
            'bagging_freq': 5,
            'verbose': -1,
            'random_state': 42
        }
        
        # Create datasets
        train_data = lgb.Dataset(X_train_scaled, label=y_train)
        val_data = lgb.Dataset(X_val_scaled, label=y_val, reference=train_data)
        
        # Train model
        self.reg_model = lgb.train(
            lgb_params,
            train_data,
            valid_sets=[val_data],
            num_boost_round=800,
            callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)]
        )
        
        # Make predictions
        y_pred = self.reg_model.predict(X_val_scaled)
        
        # Calculate metrics
        mae = mean_absolute_error(y_val, y_pred)
        mse = mean_squared_error(y_val, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_val, y_pred)
        
        # Feature importance
        feature_importance = dict(zip(X.columns, self.reg_model.feature_importance()))
        
        results = {
            'model': self.reg_model,
            'mae': mae,
            'mse': mse,
            'rmse': rmse,
            'r2': r2,
            'predictions': y_pred,
            'actual': y_val
        }
        
        return results
    
    def train_ensemble(self, X: pd.DataFrame, y_dir: pd.Series, y_move: pd.Series,
                      validation_method: str = "timeseries") -> Dict[str, Any]:
        """
        Train ensemble of direction and magnitude models.
        
        Args:
            X: Feature matrix
            y_dir: Direction targets (binary)
            y_move: Magnitude targets (continuous)
            validation_method: Validation method ('timeseries' or 'group')
            
        Returns:
            Training results dictionary
        """
        print("Training direction model...")
        dir_results = self.train_direction_model(X, y_dir)
        
        print("Training magnitude model...")
        reg_results = self.train_magnitude_model(X, y_move)
        
        # Store feature importance
        self.feature_importance = {
            'direction': dir_results['feature_importance'],
            'magnitude': reg_results['feature_importance']
        }
        
        # Combine results
        ensemble_results = {
            'direction_model': dir_results,
            'magnitude_model': reg_results,
            'feature_importance': self.feature_importance,
            'training_date': datetime.now().isoformat()
        }
        
        return ensemble_results
    
    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        """
        Make predictions using trained models.
        
        Args:
            X: Feature matrix
            
        Returns:
            DataFrame with predictions
        """
        if self.dir_model is None or self.reg_model is None:
            raise ValueError("Models not trained. Call train_ensemble first.")
        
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
        
        return results
    
    def save_models(self, filepath: str):
        """Save trained models to disk."""
        if self.dir_model is None or self.reg_model is None:
            raise ValueError("No models to save")
        
        model_data = {
            'dir_model': self.dir_model,
            'reg_model': self.reg_model,
            'scaler': self.scaler,
            'feature_importance': self.feature_importance,
            'config': self.config
        }
        
        joblib.dump(model_data, filepath)
        print(f"Models saved to {filepath}")
    
    def load_models(self, filepath: str):
        """Load trained models from disk."""
        model_data = joblib.load(filepath)
        
        self.dir_model = model_data['dir_model']
        self.reg_model = model_data['reg_model']
        self.scaler = model_data['scaler']
        self.feature_importance = model_data['feature_importance']
        self.config = model_data['config']
        
        print(f"Models loaded from {filepath}")


def train_with_walk_forward_validation(df: pd.DataFrame, 
                                     feature_cols: List[str],
                                     train_start: str = "2020-01-01",
                                     train_end: str = "2022-12-31",
                                     test_start: str = "2023-01-01",
                                     test_end: str = "2023-12-31") -> Dict[str, Any]:
    """
    Train models with walk-forward validation.
    
    Args:
        df: Full dataset with features and targets
        feature_cols: List of feature column names
        train_start: Training start date
        train_end: Training end date
        test_start: Test start date
        test_end: Test end date
        
    Returns:
        Training results dictionary
    """
    # Filter data by date ranges
    train_data = df[(df.index.get_level_values(0) >= train_start) & 
                    (df.index.get_level_values(0) <= train_end)]
    test_data = df[(df.index.get_level_values(0) >= test_start) & 
                   (df.index.get_level_values(0) <= test_end)]
    
    print(f"Training data: {len(train_data)} samples")
    print(f"Test data: {len(test_data)} samples")
    
    # Prepare features and targets
    X_train, _ = prepare_features(train_data, feature_cols)
    X_test, _ = prepare_features(test_data, feature_cols)
    
    y_dir_train = train_data['y_dir']
    y_move_train = train_data['y_move']
    y_dir_test = test_data['y_dir']
    y_move_test = test_data['y_move']
    
    # Train ensemble
    predictor = StockPredictor()
    results = predictor.train_ensemble(X_train, y_dir_train, y_move_train)
    
    # Evaluate on test set
    test_predictions = predictor.predict(X_test)
    
    # Calculate test metrics
    test_auc = roc_auc_score(y_dir_test, test_predictions['prob_up'])
    test_accuracy = accuracy_score(y_dir_test, (test_predictions['prob_up'] > 0.5).astype(int))
    test_mae = mean_absolute_error(y_move_test, test_predictions['pred_move_pct'])
    
    results['test_metrics'] = {
        'auc': test_auc,
        'accuracy': test_accuracy,
        'mae': test_mae
    }
    
    results['test_predictions'] = test_predictions
    results['test_actual'] = {
        'y_dir': y_dir_test,
        'y_move': y_move_test
    }
    
    return results


def hyperparameter_tuning(X: pd.DataFrame, y_dir: pd.Series, y_move: pd.Series,
                         param_grid: Dict[str, List] = None) -> Dict[str, Any]:
    """
    Perform hyperparameter tuning using grid search.
    
    Args:
        X: Feature matrix
        y_dir: Direction targets
        y_move: Magnitude targets
        param_grid: Parameter grid for tuning
        
    Returns:
        Best parameters and results
    """
    if param_grid is None:
        param_grid = {
            'num_leaves': [32, 64, 128],
            'learning_rate': [0.01, 0.02, 0.05],
            'feature_fraction': [0.7, 0.8, 0.9],
            'bagging_fraction': [0.7, 0.8, 0.9]
        }
    
    # This would implement grid search
    # For now, return default parameters
    best_params = {
        'num_leaves': 64,
        'learning_rate': 0.02,
        'feature_fraction': 0.8,
        'bagging_fraction': 0.8
    }
    
    return {'best_params': best_params, 'cv_scores': {}}


def create_feature_importance_report(feature_importance: Dict[str, Dict[str, float]], 
                                   top_n: int = 20) -> pd.DataFrame:
    """
    Create feature importance report.
    
    Args:
        feature_importance: Feature importance dictionary
        top_n: Number of top features to show
        
    Returns:
        DataFrame with feature importance
    """
    results = []
    
    for model_type, importance_dict in feature_importance.items():
        sorted_features = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        
        for i, (feature, importance) in enumerate(sorted_features[:top_n]):
            results.append({
                'model_type': model_type,
                'rank': i + 1,
                'feature': feature,
                'importance': importance
            })
    
    return pd.DataFrame(results)
