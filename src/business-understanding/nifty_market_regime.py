import pandas as pd
import joblib
import numpy as np
from mcp.server.fastmcp import FastMCP
from pathlib import Path

# 1. Initialize the MCP Server
mcp = FastMCP("SentimentAnalyst")

# 2. Global Load of Artifacts
# This runs once when the server starts
SYSTEM = None
DF_2024 = None

try:
    # Use absolute paths based on script location
    script_dir = Path(__file__).parent.parent.parent.resolve()
    model_path = script_dir / 'models' / 'nifty_market_regime.joblib'
    data_path = script_dir / 'data' / 'test' / 'full-featured-2024.csv'
    
    SYSTEM = joblib.load(str(model_path))
    # Pre-load the 2024 data for fast lookup
    DF_2024 = pd.read_csv(str(data_path))
    DF_2024['date'] = pd.to_datetime(DF_2024['date']).dt.tz_localize(None)  # Remove timezone for easier matching
    DF_2024['date_only'] = DF_2024['date'].dt.date  # Store date-only for matching
    
    # Compute cluster_id if not present and clusterer exists in SYSTEM
    if 'cluster_id' not in DF_2024.columns and 'clusterer' in SYSTEM:
        pca_features = ['rsi_14', 'volatility_20', 'volume', 'daily_return', 'macd_12_26', 'stoch_smoothd']
        scaled = SYSTEM['scaler'].transform(DF_2024[pca_features])
        pca_vals = SYSTEM['pca'].transform(scaled)
        DF_2024['cluster_id'] = SYSTEM['clusterer'].predict(pca_vals)
    
except Exception as e:
    print(f"Error loading system artifacts: {e}")
    raise

@mcp.tool()
def get_market_prediction(date_str: str):
    """
    Predicts Nifty 50 trend and identifies market regime for a date in 2024.
    Input format: 'YYYY-MM-DD'
    """
    if SYSTEM is None or DF_2024 is None:
        return {"error": "System artifacts not loaded. Please restart the MCP server."}
    
    target_date = pd.to_datetime(date_str).date()
    row = DF_2024[DF_2024['date_only'] == target_date]
    
    if row.empty:
        return {"error": f"No data available for {date_str}"}

    # Transform data through the saved pipeline
    pca_features = ['rsi_14', 'volatility_20', 'volume', 'daily_return', 'macd_12_26', 'stoch_smoothd']
    scaled = SYSTEM['scaler'].transform(row[pca_features])
    pca_vals = SYSTEM['pca'].transform(scaled)
    
    # Compute cluster_id if not present
    if 'cluster_id' not in row.columns or pd.isna(row['cluster_id'].values[0]):
        if 'clusterer' in SYSTEM:
            cluster_id = int(SYSTEM['clusterer'].predict(pca_vals)[0])
        else:
            # Default to cluster 1 (Panic/Abyss) if no clusterer available
            cluster_id = 1
    else:
        cluster_id = int(row['cluster_id'].values[0])
    
    # Construct input for model
    model_input = pd.DataFrame({
        'pca_1': [pca_vals[0, 0]],
        'pca_2': [pca_vals[0, 1]],
        'pca_3': [pca_vals[0, 2]],
        'cluster_id': [cluster_id],
        'is_mother_candle': [int(row['is_mother_candle'].values[0])]
    })

    # Inference
    probs = SYSTEM['model'].predict_proba(model_input)[0]
    prediction = int(np.argmax(probs))
    confidence = float(np.max(probs))
    
    regimes = {0: "Steady Bull", 1: "Panic/Abyss", 2: "Bear/Chop"}
    trends = {0: "Down", 1: "Neutral", 2: "Up"}

    return {
        "date": date_str,
        "regime": regimes.get(model_input['cluster_id'][0], "Unknown"),
        "prediction": trends[prediction],
        "confidence": f"{confidence:.2%}",
        "action": "TRADE" if confidence > 0.65 and prediction != 1 else "STAY CASH"
    }

@mcp.tool()
def get_prediction_logic(date_str: str):
    """
    Explains the 'Why' behind a specific prediction using SHAP values.
    Shows which features (PCA or Mother Candle) pushed the decision.
    """
    if SYSTEM is None or DF_2024 is None:
        return {"error": "System artifacts not loaded. Please restart the MCP server."}
    
    target_date = pd.to_datetime(date_str).date()
    row = DF_2024[DF_2024['date_only'] == target_date]
    
    if row.empty:
        return {"error": f"No data available for {date_str}"}
    
    # Preprocessing (must match training exactly)
    pca_features = ['rsi_14', 'volatility_20', 'volume', 'daily_return', 'macd_12_26', 'stoch_smoothd']
    scaled = SYSTEM['scaler'].transform(row[pca_features])
    pca_vals = SYSTEM['pca'].transform(scaled)
    
    # Compute cluster_id if not present
    if 'cluster_id' not in row.columns or pd.isna(row['cluster_id'].values[0]):
        if 'clusterer' in SYSTEM:
            cluster_id = int(SYSTEM['clusterer'].predict(pca_vals)[0])
        else:
            # Default to cluster 1 (Panic/Abyss) if no clusterer available
            cluster_id = 1
    else:
        cluster_id = int(row['cluster_id'].values[0])
    
    model_input = pd.DataFrame({
        'pca_1': [pca_vals[0, 0]],
        'pca_2': [pca_vals[0, 1]],
        'pca_3': [pca_vals[0, 2]],
        'cluster_id': [cluster_id],
        'is_mother_candle': [int(row['is_mother_candle'].values[0])]
    })

    # Get Prediction and SHAP values
    prediction = SYSTEM['model'].predict(model_input)[0]
    shap_values = SYSTEM['explainer'].shap_values(model_input)
    
    # Extract impacts for the class the model actually predicted
    # shap_values[prediction] gets the array for that class
    impacts = dict(zip(SYSTEM['features'], shap_values[prediction][0]))
    
    # Sort by absolute magnitude to find top influencers
    sorted_impacts = sorted(impacts.items(), key=lambda x: abs(x[1]), reverse=True)
    
    logic_summary = []
    for feat, val in sorted_impacts:
        direction = "Positive Influence" if val > 0 else "Negative Influence"
        logic_summary.append(f"{feat}: {val:.4f} ({direction})")

    return {
        "date": date_str,
        "primary_driver": sorted_impacts[0][0],
        "detailed_logic": logic_summary,
        "conclusion": f"The model chose this trend mainly because of {sorted_impacts[0][0]}."
    }

@mcp.tool()
def analyze_monthly_performance(month: int, year: int = 2024):
    """
    Analyzes all trading days for a specific month.
    Identifies regime shifts and the total number of trade signals.
    """
    # Filter data for the specific month
    monthly_data = DF_2024[(DF_2024['date'].dt.month == month) & 
                           (DF_2024['date'].dt.year == year)].copy()
    
    if monthly_data.empty:
        return f"No data found for month {month}/{year}."

    results = []
    
    for _, row in monthly_data.iterrows():
        # Reuse your existing prediction logic
        # (Transfoming row features through Scaler and PCA...)
        pca_features = ['rsi_14', 'volatility_20', 'volume', 'daily_return', 'macd_12_26', 'stoch_smoothd']
        scaled = SYSTEM['scaler'].transform(row[pca_features].to_frame().T)
        pca_vals = SYSTEM['pca'].transform(scaled)
        
        model_input = pd.DataFrame({
            'pca_1': [pca_vals[0, 0]], 'pca_2': [pca_vals[0, 1]], 'pca_3': [pca_vals[0, 2]],
            'cluster_id': [int(row['cluster_id'])],
            'is_mother_candle': [int(row['is_mother_candle'])]
        })

        probs = SYSTEM['model'].predict_proba(model_input)[0]
        prediction = int(np.argmax(probs))
        conf = np.max(probs)
        
        results.append({
            "date": row['date'].strftime('%Y-%m-%d'),
            "regime": int(row['cluster_id']),
            "signal": prediction,
            "confidence": conf
        })

    # Summary Statistics
    res_df = pd.DataFrame(results)
    regime_counts = res_df['regime'].value_counts().to_dict()
    trades_triggered = res_df[res_df['confidence'] >= 0.65].shape[0]

    return {
        "month": month,
        "total_days": len(res_df),
        "regime_distribution": regime_counts,
        "high_confidence_signals": trades_triggered,
        "daily_log": results
    }
    
if __name__ == "__main__":
    mcp.run()

