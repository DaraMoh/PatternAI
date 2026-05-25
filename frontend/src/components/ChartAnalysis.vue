<template>
  <div class="chart-analysis">

    <!-- ── Ticker header ──────────────────────────────────────────────── -->
    <div class="ticker-header">
      <div class="ticker-name">
        <span class="symbol">{{ result.ticker }}</span>
        <span class="company">{{ result.ticker_info.name }}</span>
      </div>
      <div class="meta-pills">
        <span class="pill" v-if="result.ticker_info.sector">{{ result.ticker_info.sector }}</span>
        <span class="pill price" v-if="result.ticker_info.current_price">
          ${{ result.ticker_info.current_price?.toFixed(2) }}
        </span>
        <span class="trend-badge" :class="trendClass">
          {{ result.analysis.overall_trend?.replace('_', ' ') }}
        </span>
      </div>
    </div>

    <!-- ── Chart + Analysis grid ──────────────────────────────────────── -->
    <div class="layout">

      <!-- Chart panel -->
      <div class="chart-panel" ref="chartPanelRef">
        <img
          :src="`data:image/png;base64,${result.chart_image}`"
          alt="Candlestick chart"
          class="chart-img"
          @load="measureChart"
        />
      </div>

      <!-- Analysis panel — same height as chart panel, scrollable -->
      <div class="analysis-panel" :style="{ maxHeight: analysisPanelHeight }">

        <!-- Key levels -->
        <div class="section" v-if="result.analysis.key_levels">
          <div class="section-label">Key Levels</div>
          <div class="levels">
            <div class="level support">
              <span class="level-tag">Support</span>
              <span class="level-value green">
                {{ result.analysis.key_levels.support ? '$' + result.analysis.key_levels.support : '—' }}
              </span>
            </div>
            <div class="level-divider" />
            <div class="level resistance">
              <span class="level-tag">Resistance</span>
              <span class="level-value red">
                {{ result.analysis.key_levels.resistance ? '$' + result.analysis.key_levels.resistance : '—' }}
              </span>
            </div>
          </div>
        </div>

        <!-- Patterns found -->
        <div class="section patterns-section">
          <div class="section-label">
            Patterns Detected
            <span class="count-badge" v-if="result.analysis.patterns_found?.length">
              {{ result.analysis.patterns_found.length }}
            </span>
          </div>

          <div v-if="!result.analysis.patterns_found?.length" class="no-patterns">
            No high-confidence patterns detected in this timeframe.
          </div>

          <div
            v-for="(pattern, i) in result.analysis.patterns_found"
            :key="i"
            class="pattern-card"
          >
            <div class="pattern-header">
              <span class="pattern-name">{{ pattern.name }}</span>
              <div class="badges">
                <span class="badge" :class="signalClass(pattern.signal)">{{ pattern.signal }}</span>
                <span class="badge" :class="confidenceClass(pattern.confidence)">{{ pattern.confidence }}</span>
              </div>
            </div>
            <p class="pattern-location">{{ pattern.location }}</p>
            <p class="pattern-explanation">{{ pattern.explanation }}</p>
            <p class="pattern-history" v-if="pattern.historical_context">{{ pattern.historical_context }}</p>
          </div>
        </div>

        <!-- Summary -->
        <div class="section">
          <div class="section-label">VLM Summary</div>
          <p class="summary-text">{{ result.analysis.summary }}</p>
        </div>

        <!-- Volume & MAs -->
        <div class="section two-col" v-if="result.analysis.volume_analysis || result.analysis.moving_averages">
          <div v-if="result.analysis.volume_analysis">
            <div class="section-label">Volume</div>
            <p class="dim-text">{{ result.analysis.volume_analysis }}</p>
          </div>
          <div v-if="result.analysis.moving_averages">
            <div class="section-label">Moving Averages</div>
            <p class="dim-text">{{ result.analysis.moving_averages }}</p>
          </div>
        </div>

        <!-- Caveat -->
        <p class="caveat">{{ result.analysis.caveat }}</p>
      </div>
    </div>

    <!-- ── Generate Overall Summary ───────────────────────────────────── -->
    <div class="summary-section">
      <div class="summary-top">
        <div class="summary-heading">
          <span class="summary-icon">✦</span>
          <div>
            <h3 class="summary-title">Generate Overall Summary</h3>
            <p class="summary-subtitle">Get a plain-language explanation tailored to your market experience</p>
          </div>
        </div>

        <div class="knowledge-tabs">
          <button
            v-for="level in knowledgeLevels"
            :key="level.value"
            class="k-tab"
            :class="{ active: selectedLevel === level.value }"
            @click="selectedLevel = level.value; generatedSummary = ''"
          >
            {{ level.label }}
          </button>
        </div>
      </div>

      <p class="level-desc">{{ currentLevel.desc }}</p>

      <button
        class="generate-btn"
        @click="generateSummary"
        :disabled="summaryLoading"
      >
        <span v-if="summaryLoading" class="gen-spinner" />
        <template v-else>
          <span>✦</span>
          <span>Generate {{ currentLevel.label }} Summary</span>
        </template>
      </button>

      <div v-if="summaryError" class="summary-error">⚠ {{ summaryError }}</div>

      <transition name="fade-up">
        <div v-if="generatedSummary" class="generated-output">
          <div class="gen-header">
            <span class="gen-level-badge" :class="`level-${selectedLevel}`">{{ currentLevel.label }}</span>
            <span class="gen-label">Summary</span>
          </div>
          <p class="gen-text">{{ generatedSummary }}</p>
        </div>
      </transition>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'

const props = defineProps({ result: Object })

/* ── Trend / badge helpers ─────────────────────────────────────────── */
const trendClass = computed(() => {
  const t = props.result.analysis.overall_trend
  if (t === 'uptrend') return 'bullish'
  if (t === 'downtrend') return 'bearish'
  return 'neutral'
})

function signalClass(signal) {
  if (['bullish', 'continuation'].includes(signal)) return 'bullish'
  if (['bearish', 'reversal'].includes(signal)) return 'bearish'
  return 'neutral'
}

function confidenceClass(conf) {
  if (conf === 'high') return 'conf-high'
  if (conf === 'medium') return 'conf-med'
  return 'conf-low'
}

/* ── Chart-panel height sync ───────────────────────────────────────── */
const chartPanelRef = ref(null)
const analysisPanelHeight = ref('none')

function measureChart() {
  nextTick(() => {
    if (chartPanelRef.value) {
      analysisPanelHeight.value = chartPanelRef.value.offsetHeight + 'px'
    }
  })
}

let ro = null
onMounted(() => {
  ro = new ResizeObserver(measureChart)
  if (chartPanelRef.value) ro.observe(chartPanelRef.value)
})
onUnmounted(() => ro?.disconnect())

// Reset when a new ticker is analysed
watch(() => props.result, () => {
  analysisPanelHeight.value = 'none'
})

/* ── Summary feature ───────────────────────────────────────────────── */
const knowledgeLevels = [
  {
    value: 'beginner',
    label: 'Beginner',
    desc: 'No jargon — plain English explanation of what the chart is doing and what it means.',
  },
  {
    value: 'intermediate',
    label: 'Intermediate',
    desc: 'Standard TA language: patterns, key levels, and what to watch for next.',
  },
  {
    value: 'expert',
    label: 'Expert',
    desc: 'Dense professional-grade analysis: confluences, setup quality, and risk parameters.',
  },
]

const selectedLevel = ref('intermediate')
const summaryLoading = ref(false)
const summaryError = ref('')
const generatedSummary = ref('')

const currentLevel = computed(() => knowledgeLevels.find(l => l.value === selectedLevel.value))

async function generateSummary() {
  summaryLoading.value = true
  summaryError.value = ''
  generatedSummary.value = ''

  try {
    const res = await fetch('http://localhost:8000/api/v1/summarize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        ticker: props.result.ticker,
        analysis: props.result.analysis,
        knowledge_level: selectedLevel.value,
      }),
    })

    if (!res.ok) {
      const data = await res.json()
      throw new Error(data.detail || 'Summary generation failed')
    }

    const data = await res.json()
    generatedSummary.value = data.summary
  } catch (e) {
    summaryError.value = e.message
  } finally {
    summaryLoading.value = false
  }
}
</script>

<style scoped>
/* ── Entry animation ─────────────────────────────────────────────────── */
.chart-analysis { animation: fadeIn 0.4s ease; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }

/* ── Ticker header ───────────────────────────────────────────────────── */
.ticker-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 12px;
}

.ticker-name { display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; }
.symbol {
  font-family: var(--font-mono);
  font-size: 28px;
  font-weight: 700;
  letter-spacing: 0.04em;
}
.company { color: var(--text-secondary); font-size: 15px; }

.meta-pills { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }

.pill {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 4px 12px;
  font-size: 12px;
  color: var(--text-secondary);
}
.pill.price { color: var(--green); border-color: rgba(38,166,154,0.3); background: rgba(38,166,154,0.06); }

.trend-badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 14px;
  border-radius: 20px;
  font-size: 12px;
  font-family: var(--font-mono);
  text-transform: capitalize;
  letter-spacing: 0.04em;
}
.trend-badge.bullish { background: rgba(38,166,154,0.12); color: var(--green); border: 1px solid rgba(38,166,154,0.25); }
.trend-badge.bearish { background: rgba(239,83,80,0.12); color: var(--red); border: 1px solid rgba(239,83,80,0.25); }
.trend-badge.neutral { background: rgba(249,202,36,0.12); color: var(--yellow); border: 1px solid rgba(249,202,36,0.25); }

/* ── Layout ──────────────────────────────────────────────────────────── */
.layout {
  display: grid;
  grid-template-columns: 1fr clamp(320px, 30%, 440px);
  gap: 20px;
  align-items: start;
  margin-bottom: 28px;
}

@media (max-width: 960px) {
  .layout { grid-template-columns: 1fr; }
}

/* ── Chart ───────────────────────────────────────────────────────────── */
.chart-panel {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}
.chart-img { width: 100%; display: block; }

/* ── Analysis panel ──────────────────────────────────────────────────── */
.analysis-panel {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow-y: auto;
  box-shadow: var(--shadow-card);
  /* max-height is set dynamically to match the chart panel's rendered height */
}

.analysis-panel::-webkit-scrollbar { width: 5px; }
.analysis-panel::-webkit-scrollbar-track { background: transparent; }
.analysis-panel::-webkit-scrollbar-thumb {
  background: var(--border-hi);
  border-radius: 3px;
}
.analysis-panel::-webkit-scrollbar-thumb:hover { background: var(--accent-dim); }

.section {
  padding: 15px 18px;
  border-bottom: 1px solid var(--border);
}
.section:last-of-type { border-bottom: none; }
.section.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }

.section-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.12em;
  color: var(--text-dim);
  margin-bottom: 10px;
  font-family: var(--font-mono);
}

.count-badge {
  background: var(--accent-dim);
  color: #a89ef5;
  font-size: 10px;
  padding: 1px 7px;
  border-radius: 10px;
  font-family: var(--font-mono);
}

/* Key levels */
.levels {
  display: flex;
  align-items: center;
  gap: 16px;
}
.level { display: flex; flex-direction: column; gap: 3px; }
.level-tag { font-size: 10px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 0.08em; }
.level-value { font-family: var(--font-mono); font-size: 17px; font-weight: 700; }
.level-divider { width: 1px; height: 32px; background: var(--border); margin: 0 4px; }
.green { color: var(--green); }
.red { color: var(--red); }

/* Patterns */
.patterns-section { padding-bottom: 6px; }
.no-patterns { font-size: 13px; color: var(--text-dim); font-style: italic; padding-bottom: 4px; }

.pattern-card {
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
  margin-bottom: 8px;
}
.pattern-card:last-child { margin-bottom: 4px; }

.pattern-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 6px;
  gap: 8px;
  flex-wrap: wrap;
}
.pattern-name {
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 700;
  line-height: 1.4;
}

.badges { display: flex; gap: 5px; flex-shrink: 0; }
.badge {
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 10px;
  text-transform: capitalize;
  font-family: var(--font-mono);
}
.badge.bullish { background: rgba(38,166,154,0.12); color: var(--green); }
.badge.bearish { background: rgba(239,83,80,0.12); color: var(--red); }
.badge.neutral { background: rgba(249,202,36,0.12); color: var(--yellow); }
.badge.conf-high { background: rgba(124,110,242,0.18); color: #a89ef5; }
.badge.conf-med { background: rgba(249,202,36,0.12); color: var(--yellow); }
.badge.conf-low { background: rgba(136,136,170,0.1); color: var(--text-secondary); }

.pattern-location { font-size: 11px; color: var(--text-dim); margin-bottom: 5px; }
.pattern-explanation { font-size: 12px; color: var(--text-secondary); margin-bottom: 5px; line-height: 1.55; }
.pattern-history { font-size: 11px; color: var(--text-dim); font-style: italic; line-height: 1.5; }

/* Summary / dim text */
.summary-text { font-size: 13px; color: var(--text-secondary); line-height: 1.65; }
.dim-text { font-size: 12px; color: var(--text-dim); line-height: 1.55; }

/* Caveat */
.caveat {
  padding: 12px 18px;
  font-size: 11px;
  color: var(--text-dim);
  line-height: 1.5;
  border-top: 1px solid var(--border);
}

/* ── Generate Overall Summary section ───────────────────────────────── */
.summary-section {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 28px 28px 24px;
  box-shadow: var(--shadow-card);
  position: relative;
  overflow: hidden;
}

.summary-section::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(124, 110, 242, 0.04) 0%, transparent 60%);
  pointer-events: none;
}

.summary-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 12px;
}

.summary-heading {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.summary-icon {
  font-size: 20px;
  color: var(--accent);
  filter: drop-shadow(0 0 8px var(--accent-glow));
  flex-shrink: 0;
  margin-top: 2px;
}

.summary-title {
  font-family: var(--font-sans);
  font-size: 17px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 3px;
}

.summary-subtitle {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.4;
}

/* Knowledge tabs */
.knowledge-tabs {
  display: flex;
  gap: 4px;
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 4px;
}

.k-tab {
  background: none;
  border: none;
  color: var(--text-secondary);
  font-family: var(--font-sans);
  font-size: 13px;
  font-weight: 500;
  padding: 7px 16px;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
  white-space: nowrap;
}

.k-tab:hover:not(.active) {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.k-tab.active {
  background: var(--accent);
  color: #fff;
  box-shadow: 0 0 12px var(--accent-glow);
}

.level-desc {
  font-size: 13px;
  color: var(--text-dim);
  line-height: 1.5;
  margin-bottom: 20px;
  padding-left: 34px;
}

/* Generate button */
.generate-btn {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 700;
  padding: 12px 24px;
  cursor: pointer;
  letter-spacing: 0.04em;
  transition: background 0.2s, box-shadow 0.2s, transform 0.1s;
  box-shadow: 0 0 0 0 var(--accent-glow);
}

.generate-btn:hover:not(:disabled) {
  background: #9080ff;
  box-shadow: 0 0 20px var(--accent-glow);
}
.generate-btn:active:not(:disabled) { transform: scale(0.97); }
.generate-btn:disabled { opacity: 0.45; cursor: not-allowed; }

.gen-spinner {
  width: 14px; height: 14px;
  border: 2px solid rgba(255,255,255,0.25);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* Summary error */
.summary-error {
  margin-top: 14px;
  color: var(--red);
  font-size: 13px;
  padding: 10px 14px;
  background: rgba(239,83,80,0.08);
  border: 1px solid rgba(239,83,80,0.2);
  border-radius: var(--radius-sm);
}

/* Generated output */
.generated-output {
  margin-top: 20px;
  background: var(--bg-surface);
  border: 1px solid var(--border-hi);
  border-radius: var(--radius);
  padding: 20px 22px;
}

.gen-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.gen-level-badge {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 10px;
  text-transform: capitalize;
  letter-spacing: 0.05em;
}
.level-beginner { background: rgba(38,166,154,0.15); color: var(--green); }
.level-intermediate { background: rgba(124,110,242,0.18); color: #a89ef5; }
.level-expert { background: rgba(249,202,36,0.12); color: var(--yellow); }

.gen-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--text-dim);
  font-family: var(--font-mono);
}

.gen-text {
  font-size: 14px;
  color: var(--text-primary);
  line-height: 1.75;
  white-space: pre-wrap;
}

/* Transition */
.fade-up-enter-active { transition: opacity 0.35s ease, transform 0.35s ease; }
.fade-up-enter-from { opacity: 0; transform: translateY(10px); }

@media (max-width: 600px) {
  .summary-section { padding: 20px 16px; }
  .knowledge-tabs { flex-wrap: wrap; }
  .k-tab { flex: 1; text-align: center; }
  .level-desc { padding-left: 0; }
}
</style>
