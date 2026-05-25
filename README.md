# PatternAI — Chart Pattern Recognizer

AI-powered stock chart technical analysis. Enter any NYSE/NASDAQ ticker to get candlestick pattern recognition, key support/resistance levels, and plain-language summaries powered by Gemini Vision — all rendered in a dark-theme Vue 3 dashboard.

## Features

- **Pattern detection** — Gemini 2.5 Flash analyses a rendered candlestick chart and returns structured JSON: pattern name, confidence, signal, location, and historical context
- **Key levels** — support and resistance prices extracted from the chart
- **Trend & indicators** — overall trend direction, SMA 20/50 overlays, volume observations
- **Generate Overall Summary** — on-demand plain-language summary targeted to Beginner, Intermediate, or Expert knowledge level
- **Responsive UI** — two-column chart + scrollable analysis panel; collapses to single column on mobile

## Project Structure

```
chart-pattern-recognizer/
├── backend/
│   ├── main.py                  # FastAPI app + CORS config
│   ├── requirements.txt
│   ├── routes/
│   │   └── analyze.py           # POST /api/v1/analyze
│   │                              POST /api/v1/summarize
│   │                              GET  /api/v1/ticker/{ticker}/info
│   └── services/
│       ├── stock.py             # yfinance OHLCV + ticker metadata
│       ├── chart.py             # mplfinance dark-theme chart renderer
│       └── vision.py            # Gemini Vision API — pattern analysis & summaries
└── frontend/
    ├── index.html
    ├── vite.config.js
    └── src/
        ├── main.js
        ├── style.css            # Base reset
        ├── App.vue              # Root layout, API calls, global styles
        └── components/
            ├── SearchBar.vue    # Ticker input + period/interval controls
            ├── ChartAnalysis.vue # Chart + analysis panel + summary generator
            └── EmptyState.vue   # Quick-pick tickers on first load
```

## Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- A [Google AI Studio](https://aistudio.google.com/) API key (Gemini)

### Backend

```bash
cd backend
python -m venv venv

# Activate the venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt

# Set your Gemini API key
export GEMINI_API_KEY=your_key_here    # macOS/Linux
set GEMINI_API_KEY=your_key_here       # Windows CMD
$env:GEMINI_API_KEY="your_key_here"    # Windows PowerShell

uvicorn main:app --reload --port 8000
```

Interactive API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## Pipeline

```
User enters ticker + period + interval
              ↓
     yfinance fetches OHLCV data
              ↓
  mplfinance renders candlestick chart
  (dark theme, SMA 20 + SMA 50 overlays)
              ↓
    Chart base64-encoded → Gemini Vision
              ↓
  Structured JSON returned (patterns, trend,
       key levels, volume, summary)
              ↓
    Vue renders chart + scrollable analysis
              ↓
  Optional: "Generate Overall Summary" calls
  /summarize with chosen knowledge level
```

## API Reference

### `POST /api/v1/analyze`

Fetches market data, renders a chart, and runs Gemini Vision analysis.

**Request**
```json
{
  "ticker": "AAPL",
  "period": "3mo",
  "interval": "1d"
}
```

| Field | Options |
|---|---|
| `period` | `1mo` `3mo` `6mo` `1y` |
| `interval` | `1d` `1wk` |

**Response**
```json
{
  "ticker": "AAPL",
  "ticker_info": {
    "name": "Apple Inc.",
    "sector": "Technology",
    "current_price": 213.45,
    "market_cap": 3200000000000,
    "52_week_high": 260.10,
    "52_week_low": 164.08
  },
  "chart_image": "<base64 PNG>",
  "analysis": {
    "patterns_found": [
      {
        "name": "Bull Flag",
        "confidence": "high",
        "signal": "bullish",
        "location": "final 15 candles",
        "explanation": "...",
        "historical_context": "..."
      }
    ],
    "overall_trend": "uptrend",
    "key_levels": { "support": 174.50, "resistance": 182.00 },
    "moving_averages": "...",
    "volume_analysis": "...",
    "summary": "...",
    "caveat": "Technical analysis is not financial advice..."
  }
}
```

---

### `POST /api/v1/summarize`

Generates a knowledge-level-targeted plain-language summary from an existing analysis.

**Request**
```json
{
  "ticker": "AAPL",
  "analysis": { ... },
  "knowledge_level": "beginner"
}
```

| `knowledge_level` | Description |
|---|---|
| `beginner` | No jargon, simple analogies, single takeaway |
| `intermediate` | Standard TA language, key levels, scenarios |
| `expert` | Confluences, setup quality, risk parameters |

**Response**
```json
{
  "summary": "...",
  "knowledge_level": "beginner"
}
```

---

### `GET /api/v1/ticker/{ticker}/info`

Lightweight metadata lookup to validate a ticker symbol.

## Stretch Goals

- [ ] Watchlist — save tickers and re-analyse on load
- [ ] Export analysis as PDF
- [ ] Historical backtest — surface past examples of the same pattern
- [ ] Side-by-side ticker comparison
- [ ] Upload a custom chart image instead of fetching live data
