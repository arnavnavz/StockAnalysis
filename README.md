# Stock Predictor

A comprehensive system for predicting next-day stock direction and magnitude using market data, news sentiment, and social signals.

## Features

- **Direction Prediction**: Binary classification (Up/Down) with confidence scoring
- **Magnitude Prediction**: Regression for next-day percentage returns
- **Multi-modal Features**: Technical indicators, news sentiment, social signals, macro data
- **Robust Backtesting**: Walk-forward validation with transaction costs
- **Daily Inference**: Automated prediction pipeline with guardrails

## Architecture

```
predictor/
├── src/
│   ├── config.py          # Configuration and constants
│   ├── ingest/            # Data ingestion modules
│   │   ├── prices.py      # Market data (Polygon/Finnhub/Yahoo)
│   │   ├── news.py        # News headlines and articles
│   │   └── social.py      # Social media signals
│   ├── features/          # Feature engineering
│   │   ├── build.py       # Feature pipeline orchestration
│   │   ├── nlp.py         # NLP and sentiment analysis
│   │   └── tech.py        # Technical indicators
│   ├── labels/            # Target generation
│   │   └── targets.py     # Direction and magnitude targets
│   ├── models/            # ML models and training
│   │   ├── train.py       # Model training
│   │   ├── infer.py       # Inference pipeline
│   │   ├── metrics.py     # Performance metrics
│   │   └── backtest.py    # Backtesting framework
│   └── utils/             # Utilities
│       ├── io.py          # I/O helpers
│       └── time.py        # Time utilities
├── data/                  # Data storage (Parquet)
├── notebooks/             # Jupyter notebooks for analysis
├── scripts/               # CLI scripts
│   ├── run_backtest.py    # Backtesting script
│   └── run_daily_infer.py # Daily inference
└── tests/                 # Unit tests
```

## Quick Start

1. **Install dependencies**:
   ```bash
   poetry install
   ```

2. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Run backtest**:
   ```bash
   poetry run python scripts/run_backtest.py
   ```

4. **Daily inference**:
   ```bash
   poetry run python scripts/run_daily_infer.py
   ```

## Configuration

Key settings in `src/config.py`:
- Data sources and API endpoints
- Feature engineering parameters
- Model hyperparameters
- Risk management rules

## Data Sources

- **Market Data**: Polygon, Finnhub, Yahoo Finance
- **News**: Polygon, Finnhub, FinancialModelingPrep, RSS
- **Social**: Twitter, Reddit, StockTwits
- **Macro**: Economic calendar, VIX, rates, USD index

## Model Architecture

- **L1 Models**: LightGBM for tabular features, transformer for NLP
- **L2 Meta-learner**: Logistic regression for direction, ridge regression for magnitude
- **Ensemble**: Stacked ensemble with confidence scoring

## Risk Management

- Corporate action adjustments
- Survivorship bias prevention
- Confidence-based abstention
- Position sizing and sector caps
- Transaction cost modeling

## Performance Metrics

- **Classification**: Accuracy, AUC, balanced accuracy
- **Regression**: MAE, RMSE, R²
- **Trading**: Sharpe ratio, Sortino ratio, max drawdown
- **Risk**: Information coefficient, turnover, hit rate

## License

MIT License
