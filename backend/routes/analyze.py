from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from services.stock import fetch_stock_data, get_ticker_info
from services.chart import generate_chart
from services.vision import analyze_chart, generate_summary

router = APIRouter()

# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------

Period = Literal["1mo", "3mo", "6mo", "1y"]
Interval = Literal["1d", "1wk"]

TIMEFRAME_LABELS = {
    ("1mo", "1d"):  "1 month (daily candles)",
    ("3mo", "1d"):  "3 months (daily candles)",
    ("6mo", "1d"):  "6 months (daily candles)",
    ("1y",  "1d"):  "1 year (daily candles)",
    ("3mo", "1wk"): "3 months (weekly candles)",
    ("6mo", "1wk"): "6 months (weekly candles)",
    ("1y",  "1wk"): "1 year (weekly candles)",
}


class AnalyzeRequest(BaseModel):
    ticker: str = Field(..., example="AAPL", description="Stock ticker symbol")
    period: Period = Field("3mo", description="Lookback window")
    interval: Interval = Field("1d", description="Candle size")


class AnalyzeResponse(BaseModel):
    ticker: str
    ticker_info: dict
    chart_image: str        # base64 PNG — rendered by the frontend
    analysis: dict          # Full VLM response matching the JSON schema


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/analyze", response_model=AnalyzeResponse, summary="Analyse a stock chart for patterns")
async def analyze_ticker(request: AnalyzeRequest):
    """
    Pipeline:
      1. Fetch OHLCV data from Yahoo Finance
      2. Render a candlestick chart with mplfinance
      3. Send the chart image to GPT-4o Vision
      4. Return the structured pattern analysis alongside the chart
    """
    ticker = request.ticker.upper().strip()
    timeframe = TIMEFRAME_LABELS.get((request.period, request.interval), f"{request.period} ({request.interval})")

    try:
        df = fetch_stock_data(ticker, period=request.period, interval=request.interval)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch market data: {e}")

    try:
        info = get_ticker_info(ticker)
    except Exception:
        info = {"name": ticker}  # Non-fatal — carry on without metadata

    try:
        chart_b64 = generate_chart(df, ticker)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chart generation failed: {e}")

    try:
        analysis = analyze_chart(chart_b64, ticker, timeframe)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"VLM analysis failed: {e}")

    return AnalyzeResponse(
        ticker=ticker,
        ticker_info=info,
        chart_image=chart_b64,
        analysis=analysis,
    )


# ---------------------------------------------------------------------------
# Summary endpoint
# ---------------------------------------------------------------------------

KnowledgeLevel = Literal["beginner", "intermediate", "expert"]


class SummaryRequest(BaseModel):
    ticker: str
    analysis: dict
    knowledge_level: KnowledgeLevel = "intermediate"


class SummaryResponse(BaseModel):
    summary: str
    knowledge_level: str


@router.post("/summarize", response_model=SummaryResponse, summary="Generate a knowledge-level-targeted plain-language summary")
async def summarize_analysis(request: SummaryRequest):
    """Calls Gemini with a level-specific prompt to produce a beginner, intermediate, or expert summary."""
    try:
        text = generate_summary(request.ticker, request.analysis, request.knowledge_level)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Summary generation failed: {e}")

    return SummaryResponse(summary=text, knowledge_level=request.knowledge_level)


@router.get("/ticker/{ticker}/info", summary="Get basic metadata for a ticker")
async def ticker_info(ticker: str):
    """Lightweight endpoint to validate a ticker and retrieve its display name."""
    try:
        info = get_ticker_info(ticker.upper().strip())
        if not info.get("name"):
            raise ValueError("Ticker not found")
        return info
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
