"""I/O utilities for the stock prediction system."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Union
import os
from pathlib import Path
import json
import pickle
import warnings

warnings.filterwarnings("ignore", category=UserWarning)


def load_data(filepath: str, **kwargs) -> pd.DataFrame:
    """
    Load data from various file formats.
    
    Args:
        filepath: Path to data file
        **kwargs: Additional arguments for pandas readers
        
    Returns:
        DataFrame with loaded data
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    if filepath.suffix == '.parquet':
        return pd.read_parquet(filepath, **kwargs)
    elif filepath.suffix == '.csv':
        return pd.read_csv(filepath, **kwargs)
    elif filepath.suffix == '.json':
        return pd.read_json(filepath, **kwargs)
    elif filepath.suffix == '.pickle':
        return pd.read_pickle(filepath, **kwargs)
    else:
        raise ValueError(f"Unsupported file format: {filepath.suffix}")


def save_data(df: pd.DataFrame, filepath: str, **kwargs):
    """
    Save DataFrame to various file formats.
    
    Args:
        df: DataFrame to save
        filepath: Output file path
        **kwargs: Additional arguments for pandas writers
    """
    filepath = Path(filepath)
    
    # Create directory if it doesn't exist
    filepath.parent.mkdir(parents=True, exist_ok=True)
    
    if filepath.suffix == '.parquet':
        df.to_parquet(filepath, **kwargs)
    elif filepath.suffix == '.csv':
        df.to_csv(filepath, **kwargs)
    elif filepath.suffix == '.json':
        df.to_json(filepath, **kwargs)
    elif filepath.suffix == '.pickle':
        df.to_pickle(filepath, **kwargs)
    else:
        raise ValueError(f"Unsupported file format: {filepath.suffix}")
    
    print(f"Data saved to {filepath}")


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from JSON file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    return config


def save_config(config: Dict[str, Any], config_path: str):
    """
    Save configuration to JSON file.
    
    Args:
        config: Configuration dictionary
        config_path: Output configuration file path
    """
    config_path = Path(config_path)
    
    # Create directory if it doesn't exist
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"Configuration saved to {config_path}")


def load_model(model_path: str):
    """
    Load trained model from file.
    
    Args:
        model_path: Path to model file
        
    Returns:
        Loaded model object
    """
    model_path = Path(model_path)
    
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    if model_path.suffix == '.pickle':
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
    elif model_path.suffix == '.joblib':
        import joblib
        model = joblib.load(model_path)
    else:
        raise ValueError(f"Unsupported model format: {model_path.suffix}")
    
    return model


def save_model(model: Any, model_path: str):
    """
    Save trained model to file.
    
    Args:
        model: Model object to save
        model_path: Output model file path
    """
    model_path = Path(model_path)
    
    # Create directory if it doesn't exist
    model_path.parent.mkdir(parents=True, exist_ok=True)
    
    if model_path.suffix == '.pickle':
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
    elif model_path.suffix == '.joblib':
        import joblib
        joblib.dump(model, model_path)
    else:
        raise ValueError(f"Unsupported model format: {model_path.suffix}")
    
    print(f"Model saved to {model_path}")


def create_directory_structure(base_path: str):
    """
    Create directory structure for the project.
    
    Args:
        base_path: Base project path
    """
    base_path = Path(base_path)
    
    directories = [
        'data/raw',
        'data/processed',
        'data/features',
        'models',
        'reports',
        'logs',
        'notebooks',
        'scripts'
    ]
    
    for directory in directories:
        dir_path = base_path / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {dir_path}")


def get_latest_file(directory: str, pattern: str = "*") -> Optional[str]:
    """
    Get the latest file matching a pattern in a directory.
    
    Args:
        directory: Directory to search
        pattern: File pattern to match
        
    Returns:
        Path to latest file or None
    """
    directory = Path(directory)
    
    if not directory.exists():
        return None
    
    files = list(directory.glob(pattern))
    
    if not files:
        return None
    
    # Sort by modification time
    latest_file = max(files, key=lambda x: x.stat().st_mtime)
    
    return str(latest_file)


def list_files(directory: str, pattern: str = "*", 
               sort_by: str = 'mtime') -> List[str]:
    """
    List files in a directory matching a pattern.
    
    Args:
        directory: Directory to search
        pattern: File pattern to match
        sort_by: Sort by 'mtime', 'name', or 'size'
        
    Returns:
        List of file paths
    """
    directory = Path(directory)
    
    if not directory.exists():
        return []
    
    files = list(directory.glob(pattern))
    
    if sort_by == 'mtime':
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    elif sort_by == 'name':
        files.sort(key=lambda x: x.name)
    elif sort_by == 'size':
        files.sort(key=lambda x: x.stat().st_size, reverse=True)
    
    return [str(f) for f in files]


def backup_file(filepath: str, backup_dir: str = None):
    """
    Create a backup of a file.
    
    Args:
        filepath: Path to file to backup
        backup_dir: Backup directory (default: same as original file)
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    if backup_dir is None:
        backup_dir = filepath.parent / 'backups'
    else:
        backup_dir = Path(backup_dir)
    
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    # Create backup filename with timestamp
    timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
    backup_filename = f"{filepath.stem}_{timestamp}{filepath.suffix}"
    backup_path = backup_dir / backup_filename
    
    # Copy file
    import shutil
    shutil.copy2(filepath, backup_path)
    
    print(f"Backup created: {backup_path}")


def clean_old_files(directory: str, pattern: str = "*", 
                    days_old: int = 30, dry_run: bool = True):
    """
    Clean old files from a directory.
    
    Args:
        directory: Directory to clean
        pattern: File pattern to match
        days_old: Age threshold in days
        dry_run: If True, only show what would be deleted
    """
    directory = Path(directory)
    
    if not directory.exists():
        return
    
    cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=days_old)
    
    files = list(directory.glob(pattern))
    old_files = [f for f in files if pd.Timestamp.fromtimestamp(f.stat().st_mtime) < cutoff_date]
    
    if dry_run:
        print(f"Would delete {len(old_files)} files:")
        for f in old_files:
            print(f"  {f}")
    else:
        for f in old_files:
            f.unlink()
            print(f"Deleted: {f}")


def get_file_info(filepath: str) -> Dict[str, Any]:
    """
    Get information about a file.
    
    Args:
        filepath: Path to file
        
    Returns:
        Dictionary with file information
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        return {}
    
    stat = filepath.stat()
    
    info = {
        'path': str(filepath),
        'name': filepath.name,
        'size': stat.st_size,
        'size_mb': stat.st_size / (1024 * 1024),
        'created': pd.Timestamp.fromtimestamp(stat.st_ctime),
        'modified': pd.Timestamp.fromtimestamp(stat.st_mtime),
        'accessed': pd.Timestamp.fromtimestamp(stat.st_atime),
        'is_file': filepath.is_file(),
        'is_dir': filepath.is_dir()
    }
    
    return info


def validate_dataframe(df: pd.DataFrame, 
                      required_columns: List[str] = None,
                      min_rows: int = 1) -> Dict[str, Any]:
    """
    Validate a DataFrame for data quality.
    
    Args:
        df: DataFrame to validate
        required_columns: List of required column names
        min_rows: Minimum number of rows required
        
    Returns:
        Dictionary with validation results
    """
    validation_results = {
        'is_valid': True,
        'errors': [],
        'warnings': [],
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict()
    }
    
    # Check if DataFrame is empty
    if df.empty:
        validation_results['is_valid'] = False
        validation_results['errors'].append("DataFrame is empty")
        return validation_results
    
    # Check minimum rows
    if len(df) < min_rows:
        validation_results['is_valid'] = False
        validation_results['errors'].append(f"DataFrame has {len(df)} rows, minimum required: {min_rows}")
    
    # Check required columns
    if required_columns:
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            validation_results['is_valid'] = False
            validation_results['errors'].append(f"Missing required columns: {missing_columns}")
    
    # Check for missing values
    missing_counts = df.isnull().sum()
    if missing_counts.sum() > 0:
        validation_results['warnings'].append(f"DataFrame has {missing_counts.sum()} missing values")
    
    # Check for infinite values
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    inf_counts = np.isinf(df[numeric_cols]).sum()
    if inf_counts.sum() > 0:
        validation_results['warnings'].append(f"DataFrame has {inf_counts.sum()} infinite values")
    
    return validation_results
