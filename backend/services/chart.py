import io
import base64
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend — must be set before importing pyplot
import mplfinance as mpf
import pandas as pd


# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
# Dark theme with high-contrast candles — optimised for VLM readability.
# A clean, uncluttered chart helps the model identify patterns accurately.

_MARKET_COLORS = mpf.make_marketcolors(
    up="#26a69a",    # teal-green for bullish candles
    down="#ef5350",  # red for bearish candles
    edge="inherit",
    wick="inherit",
    volume="in",
)

_STYLE = mpf.make_mpf_style(
    marketcolors=_MARKET_COLORS,
    gridstyle="--",
    gridcolor="#2a2a3e",
    facecolor="#0f0f1a",
    edgecolor="#2a2a3e",
    figcolor="#0f0f1a",
    y_on_right=False,
    rc={
        "axes.labelcolor": "#cccccc",
        "xtick.color": "#aaaaaa",
        "ytick.color": "#aaaaaa",
        "axes.titlecolor": "#ffffff",
    },
)


def generate_chart(df: pd.DataFrame, ticker: str) -> str:
    """
    Render a candlestick chart from OHLCV data and return it as a base64 PNG.

    The image is sized and styled to give the VLM the best chance of
    identifying patterns — high DPI, clear candle colours, volume subplot.

    Args:
        df:     DataFrame with columns Open, High, Low, Close, Volume
        ticker: Ticker symbol used in the chart title

    Returns:
        Base64-encoded PNG string (no data: prefix)
    """
    buf = io.BytesIO()

    # Add 20-day and 50-day SMAs as overlays — context that helps the VLM
    # identify trend direction and support/resistance confluences.
    add_plots = []
    if len(df) >= 20:
        sma20 = mpf.make_addplot(df["Close"].rolling(20).mean(), color="#f9ca24", width=1.2, label="SMA 20")
        add_plots.append(sma20)
    if len(df) >= 50:
        sma50 = mpf.make_addplot(df["Close"].rolling(50).mean(), color="#6ab04c", width=1.2, label="SMA 50")
        add_plots.append(sma50)

    plot_kwargs = dict(
        type="candle",
        style=_STYLE,
        ylabel="Price (USD)",
        ylabel_lower="Volume",
        volume=True,
        returnfig=True,
        figsize=(14, 8),
        tight_layout=True,
    )
    if add_plots:
        plot_kwargs["addplot"] = add_plots

    fig, axes = mpf.plot(df, **plot_kwargs)

    # Title: centered at the top in white
    axes[0].set_title(ticker, color="#ffffff", fontsize=20, fontweight="bold", pad=12, loc="center")

    # Legend: white text on a dark background to match the chart theme
    leg = axes[0].get_legend()
    if leg:
        leg.get_frame().set_facecolor("#1a1a2e")
        leg.get_frame().set_edgecolor("#2a2a3e")
        for text in leg.get_texts():
            text.set_color("#ffffff")

    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="#0f0f1a")
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode("utf-8")
    buf.close()
    import matplotlib.pyplot as plt
    plt.close(fig)

    return img_b64
