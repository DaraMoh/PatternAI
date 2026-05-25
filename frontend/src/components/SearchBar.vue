<template>
  <div class="search-bar">
    <div class="search-card">
      <div class="input-row">
        <div class="ticker-wrapper" :class="{ focused: tickerFocused }">
          <span class="ticker-prefix">$</span>
          <input
            v-model="ticker"
            class="ticker-input"
            placeholder="AAPL"
            maxlength="10"
            autocomplete="off"
            spellcheck="false"
            @keyup.enter="submit"
            @input="ticker = ticker.toUpperCase()"
            @focus="tickerFocused = true"
            @blur="tickerFocused = false"
          />
        </div>

        <div class="controls">
          <div class="select-group">
            <label>Period</label>
            <select v-model="period">
              <option value="1mo">1 Month</option>
              <option value="3mo">3 Months</option>
              <option value="6mo">6 Months</option>
              <option value="1y">1 Year</option>
            </select>
          </div>

          <div class="select-group">
            <label>Candles</label>
            <select v-model="interval">
              <option value="1d">Daily</option>
              <option value="1wk">Weekly</option>
            </select>
          </div>

          <button class="analyze-btn" :disabled="!ticker.trim() || loading" @click="submit">
            <span v-if="loading" class="spinner" />
            <template v-else>
              <span class="btn-icon">◈</span>
              <span>Analyse</span>
            </template>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({ loading: Boolean })
const emit = defineEmits(['analyze'])

const ticker = ref('')
const period = ref('3mo')
const interval = ref('1d')
const tickerFocused = ref(false)

function submit() {
  if (!ticker.value.trim() || props.loading) return
  emit('analyze', { ticker: ticker.value.trim(), period: period.value, interval: interval.value })
}
</script>

<style scoped>
.search-bar { margin-bottom: 36px; }

.search-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px 24px;
  box-shadow: var(--shadow-card);
  transition: border-color 0.2s;
}

.input-row {
  display: flex;
  gap: 14px;
  align-items: flex-end;
  flex-wrap: wrap;
}

/* Ticker input */
.ticker-wrapper {
  display: flex;
  align-items: center;
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0 16px;
  flex: 0 0 clamp(140px, 20vw, 200px);
  transition: border-color 0.2s, box-shadow 0.2s;
}
.ticker-wrapper.focused {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-glow);
}

.ticker-prefix {
  font-family: var(--font-mono);
  color: var(--accent);
  font-size: 18px;
  margin-right: 6px;
  flex-shrink: 0;
}

.ticker-input {
  background: none;
  border: none;
  outline: none;
  font-family: var(--font-mono);
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  width: 100%;
  padding: 14px 0;
  letter-spacing: 0.08em;
  min-width: 0;
}

.ticker-input::placeholder { color: var(--text-dim); }

/* Controls */
.controls {
  display: flex;
  gap: 12px;
  align-items: flex-end;
  flex-wrap: wrap;
  flex: 1;
}

.select-group {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.select-group label {
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--text-dim);
  font-family: var(--font-mono);
}

.select-group select {
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-family: var(--font-sans);
  font-size: 13px;
  padding: 10px 12px;
  cursor: pointer;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath fill='%238080a0' d='M1 1l5 5 5-5'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 10px center;
  padding-right: 28px;
}
.select-group select:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-glow);
}
.select-group select option { background: var(--bg-card); }

/* Analyse button */
.analyze-btn {
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 700;
  padding: 11px 22px;
  cursor: pointer;
  letter-spacing: 0.04em;
  transition: background 0.2s, transform 0.1s, box-shadow 0.2s;
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
  margin-left: auto;
  box-shadow: 0 0 0 0 var(--accent-glow);
}
.analyze-btn:hover:not(:disabled) {
  background: #9080ff;
  box-shadow: 0 0 16px var(--accent-glow);
}
.analyze-btn:active:not(:disabled) { transform: scale(0.97); }
.analyze-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.btn-icon { font-size: 14px; }

.spinner {
  width: 15px; height: 15px;
  border: 2px solid rgba(255,255,255,0.25);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* Responsive: stack controls on narrow screens */
@media (max-width: 600px) {
  .search-card { padding: 16px; }
  .ticker-wrapper { flex: 0 0 100%; }
  .controls { width: 100%; }
  .analyze-btn { flex: 1; justify-content: center; }
}
</style>
