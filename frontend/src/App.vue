<template>
  <div id="app">
    <header class="header">
      <div class="logo">
        <span class="logo-icon">◈</span>
        <span class="logo-text">PatternAI</span>
      </div>
      <p class="tagline">AI-powered technical chart analysis</p>
    </header>

    <main class="main">
      <SearchBar @analyze="handleAnalyze" :loading="loading" />

      <div v-if="error" class="error-banner">
        <span class="error-icon">⚠</span>
        <span>{{ error }}</span>
      </div>

      <div v-if="loading" class="loading-state">
        <div class="loading-ring" />
        <p class="loading-text">Fetching chart &amp; running analysis…</p>
      </div>

      <ChartAnalysis v-if="result" :result="result" />

      <EmptyState v-if="!result && !loading && !error" @pick="handlePick" />
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import SearchBar from './components/SearchBar.vue'
import ChartAnalysis from './components/ChartAnalysis.vue'
import EmptyState from './components/EmptyState.vue'

const result = ref(null)
const loading = ref(false)
const error = ref(null)

async function handleAnalyze({ ticker, period, interval }) {
  loading.value = true
  error.value = null
  result.value = null

  try {
    const res = await fetch('http://localhost:8000/api/v1/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ticker, period, interval }),
    })

    if (!res.ok) {
      const data = await res.json()
      throw new Error(data.detail || 'Analysis failed')
    }

    result.value = await res.json()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function handlePick(ticker) {
  handleAnalyze({ ticker, period: '3mo', interval: '1d' })
}
</script>

<style>
/* ── Fonts ───────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap');

/* ── Design tokens ───────────────────────────────────────────────────── */
:root {
  --bg-base:    #07070f;
  --bg-surface: #0d0d1c;
  --bg-card:    #121220;
  --bg-hover:   #1a1a2e;
  --border:     #242438;
  --border-hi:  #353555;
  --accent:     #7c6ef2;
  --accent-dim: #4a3fa0;
  --accent-glow: rgba(124, 110, 242, 0.18);
  --green:      #26a69a;
  --red:        #ef5350;
  --yellow:     #f9ca24;
  --text-primary:   #e4e4f0;
  --text-secondary: #8080a0;
  --text-dim:       #484865;
  --font-mono: 'Space Mono', monospace;
  --font-sans: 'DM Sans', sans-serif;
  --radius:    10px;
  --radius-sm: 6px;
  --shadow-card: 0 4px 24px rgba(0,0,0,0.4), 0 1px 4px rgba(0,0,0,0.3);
}

/* ── Reset (kept minimal — style.css has box-sizing reset) ───────────── */
body {
  background: var(--bg-base);
  color: var(--text-primary);
  font-family: var(--font-sans);
  min-height: 100vh;
}

/* ── App shell ───────────────────────────────────────────────────────── */
#app {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 clamp(16px, 4vw, 48px) 96px;
}

/* ── Header ──────────────────────────────────────────────────────────── */
.header {
  padding: 36px 0 28px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 36px;
  display: flex;
  align-items: baseline;
  gap: 20px;
  flex-wrap: wrap;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.logo-icon {
  font-size: 20px;
  color: var(--accent);
  filter: drop-shadow(0 0 8px var(--accent-glow));
}

.logo-text {
  font-family: var(--font-mono);
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.06em;
  background: linear-gradient(135deg, #a89ef5 0%, #7c6ef2 60%, #5a50c8 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.tagline {
  font-size: 13px;
  color: var(--text-dim);
  letter-spacing: 0.03em;
}

/* ── Error banner ────────────────────────────────────────────────────── */
.error-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(239, 83, 80, 0.08);
  border: 1px solid rgba(239, 83, 80, 0.25);
  border-radius: var(--radius);
  padding: 13px 18px;
  color: var(--red);
  font-size: 14px;
  margin-bottom: 28px;
}

.error-icon { font-size: 16px; flex-shrink: 0; }

/* ── Loading state ───────────────────────────────────────────────────── */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 18px;
  padding: 80px 0;
}

.loading-ring {
  width: 44px;
  height: 44px;
  border: 3px solid var(--bg-card);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.75s linear infinite;
  box-shadow: 0 0 16px var(--accent-glow);
}

.loading-text {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text-secondary);
  letter-spacing: 0.06em;
}

@keyframes spin { to { transform: rotate(360deg); } }
</style>
