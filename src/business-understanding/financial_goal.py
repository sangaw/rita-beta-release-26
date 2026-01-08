import pandas as pd
import numpy as np
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ResearchAnalyst")

@mcp.tool()
def analyze_market_dna(file_path: str):
    """
    Analyzes Nifty 50 DNA. Calculates Geometric Mean, Volatility, 
    and Percentile Distributions for 2024 expectations.
    """
    df = pd.read_csv(file_path)
    # Handle both uppercase and lowercase column names
    date_col = 'date'
    close_col = 'close'
    df[date_col] = pd.to_datetime(df[date_col])
    df = df.set_index(date_col)
    df['Returns'] = df[close_col].pct_change()
    
    # Yearly Returns for Percentile Analysis
    yearly_returns = df.resample('Y')[close_col].last().pct_change().dropna()
    
    # Stats
    cagr = (np.prod(1 + yearly_returns) ** (1 / len(yearly_returns))) - 1
    volatility = yearly_returns.std()
    prob_positive = (yearly_returns > 0).sum() / len(yearly_returns)
    
    return {
        "cagr": f"{cagr:.2%}",
        "annual_volatility": f"{volatility:.2%}",
        "win_rate_years": f"{prob_positive:.2%}",
        "percentiles": {
            "25th": f"{yearly_returns.quantile(0.25):.2%}",
            "50th_median": f"{yearly_returns.quantile(0.50):.2%}",
            "75th": f"{yearly_returns.quantile(0.75):.2%}"
        },
        "recommendation": "Use Median (50th) for conservative 2024 projection."
    }

if __name__ == "__main__":
    mcp.run()