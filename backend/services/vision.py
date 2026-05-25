import google.generativeai as genai
import base64, json, os

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-2.5-flash")

# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------
# Key design decisions:
#   1. Explicit honesty instruction — "no clear pattern" is a valid answer
#   2. Strict JSON schema with no preamble — avoids parsing headaches
#   3. Confidence tiers force the model to self-calibrate
#   4. Caveat field is always included — important for any financial tool

SYSTEM_PROMPT = """You are an expert technical analyst specialising in candlestick chart pattern recognition.
Your task is to analyse a stock chart image and identify technical patterns with precision and honesty.

CRITICAL RULES:
1. Only identify patterns you are genuinely confident about. If the chart is ambiguous or no clear pattern exists, say so — that is a valid and valuable answer.
2. Do NOT hallucinate patterns. Vague or partial formations should be flagged as low-confidence or omitted.
3. Be specific about WHERE on the chart the pattern appears (e.g., "final 12 candles", "mid-chart consolidation").
4. Return ONLY valid JSON matching the schema below — no preamble, no markdown fences.

JSON SCHEMA:
{
  "patterns_found": [
    {
      "name": "string — official pattern name e.g. 'Bull Flag', 'Head and Shoulders'",
      "confidence": "high | medium | low",
      "signal": "bullish | bearish | neutral | reversal | continuation",
      "location": "string — where on the chart",
      "explanation": "string — clear, jargon-light explanation of why this qualifies as the pattern",
      "historical_context": "string — what this pattern has historically signalled and approximate success rate"
    }
  ],
  "overall_trend": "uptrend | downtrend | sideways",
  "key_levels": {
    "support": "number or null",
    "resistance": "number or null"
  },
  "moving_averages": "string — brief observation about SMA lines if visible",
  "volume_analysis": "string — brief observation about volume behaviour",
  "summary": "string — 2-3 sentence plain-English overview a non-expert could understand",
  "caveat": "Technical analysis is not financial advice. Past patterns do not guarantee future results."
}

If no patterns are found, return an empty array for patterns_found and explain in summary."""


# ---------------------------------------------------------------------------
# Knowledge-level prompts for the plain-language summary endpoint
# ---------------------------------------------------------------------------

_SUMMARY_PROMPTS = {
    "beginner": """You are explaining a stock chart analysis result to a complete beginner who has zero investing or trading background.
Rules:
- Use plain everyday English — no jargon whatsoever. If a technical term is unavoidable, explain it immediately in parentheses, e.g. "support level (a price the stock tends not to drop below)".
- Focus on: what direction is the stock moving? Is there anything noteworthy? What should a careful new investor take away?
- Use simple analogies where helpful (e.g. "like a ball bouncing off the floor").
- Keep the response under 150 words.
- End with one clear takeaway sentence.""",

    "intermediate": """You are summarising a stock technical analysis for someone with 1–3 years of trading experience.
Rules:
- Use standard TA terminology — they know: trends, support/resistance, volume, moving averages, and common patterns (head & shoulders, flags, double tops, etc.).
- Reference the specific patterns and price levels identified in the data.
- Discuss what the key levels to watch are and what a breakout or breakdown would mean.
- Keep the response under 200 words.
- Be practical and balanced — mention both bullish and bearish scenarios where relevant.""",

    "expert": """You are writing a technical brief for an experienced trader or analyst.
Rules:
- Use precise professional terminology without hand-holding.
- Reference pattern formation quality, confluence factors (e.g. MA positioning, volume confirmation), and timeframe significance.
- Discuss the setup: potential entries, invalidation levels, targets, and risk/reward if the data warrants it.
- Comment on volume and MA confluence where visible.
- Keep the response under 250 words. Be direct, actionable, and honest about uncertainty.""",
}


def generate_summary(ticker: str, analysis: dict, knowledge_level: str) -> str:
    prompt = _SUMMARY_PROMPTS.get(knowledge_level, _SUMMARY_PROMPTS["intermediate"])
    analysis_json = json.dumps(analysis, indent=2)

    response = model.generate_content([
        prompt,
        f"Stock: {ticker}\n\nAnalysis data:\n{analysis_json}\n\nWrite the summary now.",
    ])

    return response.text.strip()


def analyze_chart(image_b64: str, ticker: str, timeframe: str) -> dict:
    image_bytes = base64.b64decode(image_b64)
    image_part = {"mime_type": "image/png", "data": image_bytes}

    response = model.generate_content([
        SYSTEM_PROMPT,
        f"Analyse this {timeframe} candlestick chart for {ticker}.",
        image_part
    ])

    raw = response.text.strip().strip("```json").strip("```")
    return json.loads(raw)