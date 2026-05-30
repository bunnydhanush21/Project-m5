# SELF EVOLUTION ENGINE
## Complete Analysis of AI Bravo's Autonomous Self-Improvement Architecture

---

## 1. Overview

AI Bravo contains a **fully autonomous self-improvement loop** — the system evaluates its own trading performance, adjusts strategy parameters without human intervention, and runs Darwinian strategy evolution cycles to discover superior parameter sets. This document provides an evidence-based breakdown of every component.

---

## 2. Three-Layer Evolution Stack

```
┌──────────────────────────────────────────────────────────────┐
│  LAYER 3: STRATEGY EVOLUTION (ai/strategy_evolver.py)        │
│  Darwinian variation + cross-asset backtesting               │
│  Runs every 30 minutes                                       │
├──────────────────────────────────────────────────────────────┤
│  LAYER 2: PARAMETER SELF-IMPROVEMENT (ai/self_improver.py)   │
│  Evidence-based parameter adjustment                         │
│  Triggers every 10 trades                                    │
├──────────────────────────────────────────────────────────────┤
│  LAYER 1: PERSISTENT MEMORY (ai/memory.py)                   │
│  SQLite trade log + adjustment history + session metrics     │
│  Continuous, every trade                                     │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. Layer 1: Persistent Memory (`ai/memory.py`)

### SQLite Schema (WAL Mode)

```sql
trades              -- every executed trade, full lifecycle
strategy_versions   -- parameter snapshots
performance_sessions -- session-level aggregates
adjustments         -- what was changed and why (audit trail)
regime_history      -- historical market regime classifications
```

### Key Analytics Queries Available

| Method | Purpose |
|--------|---------|
| `get_win_rate_by_regime()` | Performance breakdown by TRENDING/RANGING/HIGH_VOL |
| `get_win_rate_by_confidence_band()` | Win rate at 0-3, 4-5, 6-7, 8-10 confidence buckets |
| `get_performance_by_asset()` | Per-asset P&L, win rate, slippage, avg R:R |
| `get_consecutive_losses()` | Current losing streak (tilt detection) |
| `get_contradiction_report()` | Flags signals contradicting historical evidence |
| `get_decision_history(asset)` | Last N decisions for an asset with outcomes |
| `get_pattern_memory()` | Best/worst regime and asset from history |

### NorthStar Context Integration

```python
# ai/north_star.py — Obsidian-inspired persistent context
self.north_star.build_context()
```

This provides ATLAS with a persistent "memory" across sessions — best-performing regimes, worst-performing assets, recent losses, adjustment history — all injected into the LLM system prompt.

---

## 4. Layer 2: SelfImprover (`ai/self_improver.py`)

### Trigger Mechanism

```python
EVAL_INTERVAL = 10  # Evaluate every 10 completed trades

def on_trade_complete(self, trade):
    self._trades_since_eval += 1
    if self._trades_since_eval >= self.EVAL_INTERVAL:
        self._trades_since_eval = 0
        return self.run_evaluation()
```

### Mutable Parameters

All parameters below are autonomously adjusted:

| Parameter | Initial | Range | Description |
|-----------|---------|-------|-------------|
| `confidence_threshold` | 55 | 35-85 | Minimum LLM confidence to trade |
| `sl_pct_default` | 0.015 | 0.5%-5% | Default stop loss percentage |
| `tp_pct_default` | 0.030 | 1%-10% | Default take profit percentage |
| `max_allocation_pct` | 0.15 | 3%-15% | Max account % per trade |
| `risk_per_trade_pct` | 1.0 | 0.5%-2% | Risk per trade |
| `min_rr_ratio` | 1.5 | 1.0-3.0 | Minimum required R:R ratio |
| `max_daily_trades` | 30 | 5-50 | Daily trade frequency cap |
| `streak_pause_threshold` | 5 | 2-10 | Loss streak before mandatory pause |

### Evaluation Logic (run_evaluation)

```
1. COMPUTE METRICS
   analyzer.compute_session_metrics() → win_rate, sharpe, expectancy, max_dd

2. DETECT DEGRADATION
   analyzer.detect_degradation() → {status: "degraded"|"ok", alerts: [...]}

3. GENERATE ADJUSTMENTS (7 evaluators)
   ├── _evaluate_confidence_threshold()  → Based on confidence band win rates
   ├── _evaluate_sl_tp()                 → Based on achieved R:R vs target
   ├── _evaluate_position_sizing()       → Based on drawdown + degradation
   ├── _evaluate_rr_ratio()              → Based on avg achieved R:R
   ├── _evaluate_overtrading()           → Based on daily trade count
   ├── _evaluate_regime_performance()    → Regime-specific confidence override
   └── _check_past_adjustment_outcomes() → REVERTS if previous change made things worse

4. GATE ADJUSTMENTS
   Critical → Always apply
   High     → Apply if degrading
   Medium   → Apply if <3 recent changes
   Low      → Apply if <3 recent changes

5. APPLY AND LOG
   self.params[param] = new_value
   memory.log_adjustment(param, old, new, reason)
   confidence_scorer.threshold = new_value
```

### Self-Improvement Rules (Evidence-Based)

**Confidence Threshold Increase:**
- Trigger: Low-confidence band (0-3) has <35% win rate AND at least 5 trades
- Action: Raise threshold by +5 (max 80)
- Reason: Low-confidence trades are losing money, raise the bar

**Confidence Threshold Decrease:**
- Trigger: Win rate >65% but very low trade count (<5)
- Action: Lower threshold by -5 (min 40)
- Reason: Too restrictive, missing good setups

**SL Tightening:**
- Trigger: WR >55% but avg R:R <1.2
- Action: SL × 0.85 (min 0.5%)
- Reason: Winning but with poor R:R — tighter SL improves ratio

**SL Widening:**
- Trigger: WR <40% AND avg R:R <1.0
- Action: SL × 1.2 + TP × 1.15
- Reason: Getting stopped out prematurely

**TP Widening:**
- Trigger: Expectancy >0.5 AND WR >50%
- Action: TP × 1.1 (max 10%)
- Reason: Strong expectancy — let winners run more

**Position Sizing Reduction:**
- Trigger: `detect_degradation()` returns "degraded"
- Action: max_allocation × 0.7 (min 3%)
- Priority: HIGH

**Position Sizing Increase:**
- Trigger: Sharpe >1.5 AND WR >55% AND max_drawdown <3%
- Action: max_allocation × 1.1 (max 15%)
- Priority: LOW (cautious)

**Overtrading Reduction:**
- Trigger: Daily trades > max_daily_trades
- Action: max_daily_trades × 0.8
- Priority: HIGH

**Revenge Trading Prevention:**
- Trigger: `check_overtrading()` returns revenge_trading=True
- Action: streak_pause_threshold - 1 (min 2)
- Priority: CRITICAL

**Past Adjustment Reversion:**
- Trigger: Win rate dropped >10% since last evaluation
- Action: Revert the most recent parameter change
- Priority: HIGH
- Only one reversion per evaluation cycle

---

## 5. Layer 3: StrategyEvolver (`ai/strategy_evolver.py`)

### Trigger

```python
# engine.py
async def _self_improvement_task(self):
    while self.running:
        await asyncio.sleep(1800)  # Every 30 minutes
        result = await loop.run_in_executor(
            None,
            self.strategy_evolver.evolve_and_select,
            self.self_improver.get_params()
        )
```

### AI Rule Generation (Gemini 2.5 Pro)

```python
def generate_ai_strategy_rules(self, asset="BTC-USD") -> dict:
    """Ask Gemini to generate a new JSON rule-set for the Backtester."""
    # Prompt instructs: "Available indicators: ema_9, ema_21, rsi_14, Close"
    # Returns: {"buy": [...rules...], "sell": [...rules...]}
```

Gemini 2.5 Pro is asked to generate trading rules from scratch, instructed to:
- Avoid sideways markets (trend confirmation required)
- Avoid curve-fitting (rules tested across multiple assets simultaneously)
- Focus on Net Profit and Max Drawdown ratio

### Cross-Asset Backtesting

```python
backtester = BacktestEngine(
    symbols=["BTC-USD", "ETH-USD", "AAPL", "EURUSD=X"],
    rules=ai_rules
)
bt_metrics = backtester.run()
```

The generated rules are immediately tested across 4 assets simultaneously — rules that only work on one asset are rejected (anti-overfitting).

### Ranking Database

```python
rank_db = RankingDB()
rank_db.save_and_rank(tag, bt_metrics, json.dumps(ai_rules))
```

All tested strategies are saved to an XLSX ranking database for comparison across generations.

### Promotion Threshold

```python
MIN_IMPROVEMENT_PCT = 10  # Must be 10% better to justify promotion

if bt_metrics.get("risk_reward_score", 0) > 10.0:
    memory.save_strategy_version(version_tag, params, metrics, reason)
    memory.promote_strategy(version_id)
```

Only strategies with ≥10% expectancy improvement AND a cross-asset risk/reward score >10.0 are promoted.

### Gaussian Mutation (Parameter Variation)

```python
MAX_MUTATION_PCT = 20  # Max 20% deviation per mutation

for param in mutated_params:
    max_delta = current * (MAX_MUTATION_PCT / 100)
    delta = random.gauss(0, max_delta)  # Gaussian — not uniform
    new_val = clamp(current + delta, lo, hi)
```

Mutations are Gaussian (not uniform), centering around current values — this ensures exploration without wild jumps.

---

## 6. QuantIntelligenceSystem (`ai/quant_intelligence.py`)

A separate quantitative validation layer that runs every 15 minutes:

```python
async def _qis_analysis_task(self):
    await asyncio.sleep(900)  # 15 minutes
    loop.run_in_executor(None, quant_intelligence.run_full_analysis, regimes, None)
```

Provides:
- Monte Carlo simulation
- Statistical validation of signals
- Sharpe/expectancy/drawdown forward estimates
- Win probability computation

---

## 7. KnowledgeBase Reconciliation (`ai/knowledge_base.py`)

Every 30 minutes, the KnowledgeBase runs `reconcile()`:
- Detects contradictions in trading history
- Synthesizes patterns across sessions
- Provides grounded intelligence to ATLAS via NorthStar context

On engine shutdown: `knowledge_base.synthesize()` is called — final pattern extraction before process exit.

---

## 8. Evolution Loop State Diagram

```
                    ┌─────────────────────┐
                    │   Trade Executed    │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  memory.log_trade() │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
              ┌──── │  trades_since_eval  │
              │     │  >= 10?             │
              │     └──────────┬──────────┘
              │                │ YES
              │     ┌──────────▼──────────┐
              │     │   run_evaluation()  │
              │     │   7 evaluators      │
              │     └──────────┬──────────┘
              │                │
              │     ┌──────────▼──────────┐
              │     │  Apply adjustments  │
              │     │  Log to memory      │
              │     └──────────┬──────────┘
              │                │
              │     ┌──────────▼──────────┐
              │     │ update ATLAS params │
              │     │ confidence_threshold│
              │     │ sl_pct, tp_pct, etc │
              │     └─────────────────────┘
              │
              └──── (NO: continue trading)

                    Every 30 minutes:
                    ┌─────────────────────┐
                    │ StrategyEvolver     │
                    │ 1. AI rules (Gemini)│
                    │ 2. Cross-asset BT   │
                    │ 3. Gaussian mutate  │
                    │ 4. Pseudo-backtest  │
                    │ 5. Promote if +10%  │
                    └─────────────────────┘
```

---

## 9. Maturity Assessment

| Capability | Implementation Depth | Verdict |
|------------|---------------------|---------|
| Autonomous parameter adjustment | Full — 7 evaluators, data-backed | **Mature** |
| Reversion on negative outcomes | Implemented — compares eval periods | **Mature** |
| Darwinian strategy variation | Gaussian mutation + selection | **Mature** |
| AI-generated rule sets | Gemini 2.5 Pro → JSON rules | **Mature** |
| Cross-asset backtesting | 4 assets, BacktestEngine | **Mature** |
| Persistent memory | SQLite WAL, full schema | **Mature** |
| Regime-aware adjustment | Per-regime confidence overrides | **Mature** |
| Revenge trading detection | Streak threshold adjustment | **Mature** |
| NorthStar/KnowledgeBase | Obsidian-inspired pattern memory | **Mature** |
| Monte Carlo validation | QIS runs every 15 min | **Implemented** |
| Online learning (weights) | Not implemented | **Gap** |
| Genetic programming | Not implemented | **Gap** |
