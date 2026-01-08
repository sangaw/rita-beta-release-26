from mcp.server.fastmcp import FastMCP
import random

# Initialize the MCP Server
mcp = FastMCP("ExampleMCPServer")

@mcp.tool()
def get_market_data(ticker: str):
    """Fetches the current price and 24h change for a given ticker."""
    # In a real app, you'd use yfinance or a Broker API here
    mock_price = round(random.uniform(100, 500), 2)
    mock_change = round(random.uniform(-5, 5), 2)
    return {
        "ticker": ticker.upper(),
        "price": mock_price,
        "change_percent": f"{mock_change}%"
    }

@mcp.tool()
def calculate_risk_metrics(entry_price: float, stop_loss: float, account_size: float):
    """Calculates the risk-to-reward ratio and position sizing."""
    risk_per_share = entry_price - stop_loss
    if risk_per_share <= 0:
        return "Error: Stop loss must be below entry price for a Long position."
    
    # Risking 1% of account per trade
    risk_amount = account_size * 0.01
    position_size = int(risk_amount / risk_per_share)
    
    return {
        "risk_per_share": round(risk_per_share, 2),
        "suggested_position_size": position_size,
        "total_risk_dollars": round(risk_amount, 2),
        "mdd_impact": "Negligible" if position_size < 100 else "High"
    }

if __name__ == "__main__":
    mcp.run()