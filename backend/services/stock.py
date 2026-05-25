import yfinance as yf
import pandas as pd


def fetch_stock_data(ticker: str, period: str = "3mo", interval: str = "1d") -> pd.DataFrame:
    """
    Fetch OHLCV data for a given ticker symbol.

    Args:
        ticker:   Stock symbol e.g. "AAPL"
        period:   Lookback window — "1mo", "3mo", "6mo", "1y"
        interval: Candle size   — "1d" (daily), "1wk" (weekly), "1h" (hourly)

    Returns:
        DataFrame with columns: Open, High, Low, Close, Volume
    """
    stock = yf.Ticker(ticker)
    df = stock.history(period=period, interval=interval)

    if df.empty:
        raise ValueError(f"No data found for ticker '{ticker}'. Check the symbol and try again.")

    # Drop timezone info from index — mplfinance prefers naive datetimes
    df.index = df.index.tz_localize(None)

    return df[["Open", "High", "Low", "Close", "Volume"]]


def get_ticker_info(ticker: str) -> dict:
    """Return a small metadata dict for a ticker."""
    stock = yf.Ticker(ticker)
    info = stock.info

    return {
        "name": info.get("longName", ticker),
        "sector": info.get("sector", "Unknown"),
        "industry": info.get("industry", "Unknown"),
        "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
        "market_cap": info.get("marketCap"),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
    }
