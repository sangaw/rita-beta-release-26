# Agentic Trading System Configuration

## Data Sources
- **NIFTY_HISTORICAL_DATA**: "data\raw\nifty-2010-2023.csv"
- **TRAINING_RANGE**: 2000 - 2023
- **TEST_YEAR**: 2024
- **ACTUAL_YEAR**: 2025

## Constraints
- **Sharpe Ratio**: > 1.0
- **Max Drawdown**: < 10%

## Execution Flow
1. Use `research_analyst` to pull data from NIFTY_HISTORICAL_DATA.
2. Calculate the 2024 expected return as the benchmark.

## MCP Tools

### ResearchAnalyst
- **analyze_market_dna**: Analyzes Nifty 50 historical data to calculate CAGR, volatility, win rate, and percentile distributions (25th, 50th, 75th) for setting realistic return expectations.

### SentimentAnalyst (Nifty Market Regime)
- **get_market_prediction**: Predicts Nifty 50 trend (Up/Down/Neutral) and identifies market regime (Steady Bull, Panic/Abyss, Bear/Chop) for a specific date in 2024. Returns confidence level and trading action (TRADE if confidence > 65% and prediction != Neutral, otherwise STAY CASH).
  - Input: `date_str` (format: 'YYYY-MM-DD')
  - Output: date, regime, prediction, confidence, action

- **get_prediction_logic**: Explains the reasoning behind a prediction using SHAP values. Shows which features (PCA components or Mother Candle) influenced the decision.
  - Input: `date_str` (format: 'YYYY-MM-DD')
  - Output: date, primary_driver, detailed_logic, conclusion

- **analyze_monthly_performance**: Analyzes all trading days for a specific month. Identifies regime shifts, regime distribution, and counts high-confidence trade signals (confidence >= 65%).
  - Input: `month` (int), `year` (int, default: 2024)
  - Output: month, total_days, regime_distribution, high_confidence_signals, daily_log