<template>
  <div class="empty-state">
    <div class="hero">
      <span class="hero-icon">◈</span>
      <h2 class="hero-title">Analyse any stock</h2>
      <p class="hero-desc">
        Enter a ticker above to get AI-powered candlestick pattern recognition,
        key support/resistance levels, and a plain-language summary — all in seconds.
      </p>
    </div>

    <p class="suggestions-label">Quick picks</p>
    <div class="grid">
      <button
        class="suggestion"
        v-for="t in tickers"
        :key="t.symbol"
        @click="$emit('pick', t.symbol)"
      >
        <span class="s-symbol">{{ t.symbol }}</span>
        <span class="s-name">{{ t.name }}</span>
      </button>
    </div>
  </div>
</template>

<script setup>
defineEmits(['pick'])

const tickers = [
  { symbol: 'AAPL', name: 'Apple Inc.' },
  { symbol: 'TSLA', name: 'Tesla Inc.' },
  { symbol: 'NVDA', name: 'NVIDIA Corp.' },
  { symbol: 'SPY',  name: 'S&P 500 ETF' },
  { symbol: 'MSFT', name: 'Microsoft Corp.' },
  { symbol: 'AMZN', name: 'Amazon.com' },
]
</script>

<style scoped>
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40px 0 24px;
  animation: fadeIn 0.4s ease;
}
@keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }

.hero {
  text-align: center;
  max-width: 480px;
  margin-bottom: 44px;
}

.hero-icon {
  display: block;
  font-size: 36px;
  color: var(--accent);
  filter: drop-shadow(0 0 16px var(--accent-glow));
  margin-bottom: 16px;
}

.hero-title {
  font-family: var(--font-sans);
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 10px;
  letter-spacing: -0.01em;
}

.hero-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.65;
}

.suggestions-label {
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--text-dim);
  font-family: var(--font-mono);
  margin-bottom: 12px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  width: 100%;
  max-width: 520px;
}

.suggestion {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 14px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  transition: border-color 0.2s, background 0.2s, box-shadow 0.2s;
  text-align: left;
}
.suggestion:hover {
  border-color: var(--accent);
  background: var(--bg-hover);
  box-shadow: 0 0 12px var(--accent-glow);
}

.s-symbol {
  font-family: var(--font-mono);
  font-size: 15px;
  font-weight: 700;
  color: var(--accent);
}
.s-name { font-size: 11px; color: var(--text-secondary); line-height: 1.3; }

@media (max-width: 480px) {
  .grid { grid-template-columns: repeat(2, 1fr); max-width: 340px; }
}
</style>
