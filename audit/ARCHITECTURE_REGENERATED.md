# ARCHITECTURE REGENERATED
## AI Bravo — Complete System Architecture (Evidence-Based Reconstruction)

---

## 1. System Identity

**AI Bravo** is a single-operator, local-only, macOS Apple Silicon native AI trading workstation. It runs exclusively on `aarch64-apple-darwin` and makes zero cloud dependencies for its core execution — all LLM inference, data processing, and order execution happens on-device or via direct TCP to exchange servers.

---

## 2. Runtime Process Map

```
python main.py
│
├── asyncio.run(boot())
│   │
│   ├── Task: engine.run()                    ← Core Engine (all trading logic)
│   ├── Task: server.serve()                  ← FastAPI on :8000 (dashboard API)
│   └── Executor: run_mcp_server()            ← FastMCP SSE on :8080 (optional)
│
└── [Rust bravo_core]                         ← Compiled .so, auto-imported
    imported by: engine.py, mcp_server.py,
                 pattern_detector.py, extractor.py
```

---

## 3. EventEngine Task Graph

`core/engine.py` — The `EventEngine.run()` method spawns 10+ concurrent asyncio tasks:

```
EventEngine.run()
├── Task: main_loop()                   [always]   Interval-based trading cycle
├── Task: latency_report_task()         [always]   5-min performance logging
├── Task: _self_improvement_task()      [opt]      30-min Darwinian evolution
├── Task: _qis_analysis_task()          [opt]      15-min Quant Intelligence System
├── Task: _news_fetch_task()            [opt]      5-min news refresh (7+ sources)
├── Task: _sentiment_fetch_task()       [opt]      2-min Fear & Greed refresh
├── Task: _macro_fetch_task()           [opt]      1-min FXStreet calendar
├── Task: _microstructure_fetch_task()  [opt]      5-sec order book imbalance
├── Task: _kb_reconcile_task()          [opt]      30-min knowledge base sync
└── Task: heartbeat.run_loop()          [opt]      30-min AI self-check
```

Each optional task is gated by `self.active_brains` dict — toggled live via dashboard API.

---

## 4. Main Trading Cycle (Detailed)

`engine.py:_run_cycle()` executes every N minutes (configurable interval):

```
Step 1: DATA INGEST
  ├── asyncio.gather(*[_fetch_asset(a) for a in assets])
  ├── Per asset:
  │   ├── exchange.get_current_price()
  │   ├── exchange.get_candles(interval, 100)      [1h]
  │   ├── exchange.get_candles("5m", 50)
  │   ├── exchange.get_candles("4h", 50)
  │   ├── RollingWindow.add_tick()                 [fast_features]
  │   └── TimeframeAnalyzer.check_confluence()     [skip if mixed]
  └── Timeout: 3 seconds per gather

Step 2: REGIME DETECTION
  ├── RegimeDetector.classify(H, L, C, V, asset)
  └── Emits: TRENDING_UP | TRENDING_DOWN | RANGING | HIGH_VOLATILITY

Step 3: ACCOUNT STATE
  ├── exchange.get_user_state()
  ├── EquityMonitor.evaluate(session_pnl_pct)      [halt if limit hit]
  └── PositionManager.manage_all()                 [BE + partial TP + ATR trail]

Step 4: CONTEXT ASSEMBLY (ATLAS.update_context)
  ├── regime_context      ← RegimeDetector output
  ├── ai_params           ← SelfImprover.get_params()
  ├── performance_summary ← TradeAnalyzer.compute_session_metrics()
  ├── news_context        ← NewsBrain (cached, refreshed async)
  ├── ea_consensus        ← EAStrategyIntelligence.evaluate() per asset
  ├── sentiment_context   ← SentimentBrain (cached)
  ├── macro_context       ← MacroBrain (cached)
  └── microstructure_context ← MicrostructureBrain (cached)

Step 5: ATLAS MULTI-AGENT PREDICTION
  ├── [antigravity]: Spawn Technical + Sentiment subagents → Executive consensus
  └── [other providers]:
      ├── Concurrent: _run_technical_analyst() [Groq fast-path if available]
      ├── Concurrent: _run_sentiment_analyst()
      ├── Sequential: _run_bull_bear_debate()
      └── Sequential: _run_trader_consensus()   [final JSON decision]

Step 6: PRE-TRADE VALIDATION
  ├── PreTradeValidator.validate(decision, context)
  ├── Confidence < threshold → HOLD
  └── AccountManager.rule_engine.validate() per account

Step 7: EXECUTION
  ├── PositionSizer.calculate_lot_size(balance, sl_pips)
  ├── apply size_multiplier from EquityMonitor
  ├── exchange.place_buy_order() or place_sell_order()
  └── Latency tracked (nanosecond via NanoTracker if Rust available)

Step 8: POST-TRADE
  ├── memory.log_trade()     [SQLite]
  ├── event_log.log()        [JSONL]
  └── _write_diary()         [decisions.jsonl]

Step 9: TELEGRAM SIGNALS (if active)
  └── _process_telegram_signals()
      ├── Query signals WHERE status = 'QUEUED_FOR_EXECUTION'
      ├── Route to all accounts in account_manager
      ├── Split lot across TP1/TP2/TP3
      └── Update status: EXECUTED | PARTIAL_FAIL
```

---

## 5. AI Intelligence Architecture

### 5.1 ATLAS Multi-Agent Orchestration

```
ATLASStrategy (ai/atlas_agent.py)
│
├── Providers: openai | anthropic | google | groq | apifreellm | mlx | antigravity
│
├── Debate Architecture (non-antigravity):
│   ├── Technical Analyst Agent     → Groq fast-path (3s timeout)
│   ├── Sentiment Analyst Agent     → Main provider
│   ├── Bull vs Bear Debater        → Main provider
│   └── Trader Consensus Executive  → Main provider (final JSON)
│
├── Antigravity Architecture:
│   └── LocalAgent(enable_subagents=True)
│       ├── spawn: Technical Analyst subagent
│       ├── spawn: Sentiment Analyst subagent
│       └── structured_output(AtlasResponse)
│
├── Response Cache: TTL=300s (avoids redundant LLM calls in flat markets)
│
└── System Prompt Structure (atlas_prompt.py):
    ├── ATLAS_IDENTITY (5 roles: Quant/Trader/Architect/cTrader Engineer/Risk Manager)
    ├── 10 Institutional Frameworks (Goldman, Morgan Stanley, Bridgewater, JPMorgan...)
    ├── 5-Dimensional Scoring Rubric (0-100 composite)
    ├── Bull/Bear/Base Case Framework
    ├── Edge Identification Requirements
    ├── Live Regime Context injection
    ├── EA Consensus injection (20 EAs)
    ├── Sentiment/Macro/Microstructure injection
    ├── NorthStar + Skill context injection
    └── 8-Stage Reasoning Protocol
```

### 5.2 Intelligence Subsystem Map

```
┌─────────────────────────────────────────────────────────────┐
│                    AI INTELLIGENCE LAYER                    │
├─────────────────┬──────────────────┬───────────────────────┤
│ MARKET SENSING  │ SELF-IMPROVEMENT  │ KNOWLEDGE PERSISTENCE │
├─────────────────┼──────────────────┼───────────────────────┤
│ NewsBrain       │ SelfImprover      │ TradingMemory (SQLite)│
│ SentimentBrain  │ StrategyEvolver   │ NorthStar             │
│ MacroBrain      │ ModelMonitor      │ TradingKnowledgeBase  │
│ MicroBrain      │ ConfidenceScorer  │ EventLog (JSONL)      │
│ EAStrategyIntel │ TradeAnalyzer     │ SkillRegistry         │
│ RegimeDetector  │ QuantIntelSystem  │ Heartbeat (30m)       │
│ PatternDetector │ BacktestEngine    │ ResponseCache (5m)    │
└─────────────────┴──────────────────┴───────────────────────┘
```

---

## 6. Trading Execution Architecture

### 6.1 Exchange Layer

```
BravoExchange (trading/exchange_api.py)  ← Abstraction interface
├── CTraderExchange (trading/ctrader_client.py)
│   ├── ctrader-open-api (Python Protobuf client)
│   ├── Twisted TCP reactor
│   └── Direct connection to cTrader servers (live/demo)
└── PaperExchange (trading/paper_exchange.py)
    └── In-memory simulation for prop firm rule validation
```

### 6.2 Multi-Account Architecture

```
AccountManager (core/account_manager.py)
├── accounts: {id: (CTraderExchange, RuleProfile)}
├── add_account(id, config, profile)
├── connect_all()
└── get_exchanges() → [(id, exchange, profile)]

RuleEngine (core/rule_engine.py)
├── validate(signal, context, profile)
├── profile["risk_rules"]["daily_loss_limit_pct"]
├── profile["risk_rules"]["max_drawdown_pct"]
├── profile["trading_rules"]["allowed_symbols"]
├── profile["trading_rules"]["max_lot_size"]
└── profile["ai_rules"]["min_confidence_score"]
```

### 6.3 Position Lifecycle

```
Signal → PositionSizer → RuleEngine → Exchange.place_order()
                                       │
                                       └── ticket
                                           │
                                      PositionManager.manage_all()
                                           ├── Break-even automation
                                           ├── Partial TP execution
                                           └── ATR trailing stop
```

---

## 7. Rust Execution Core (bravo_core)

```
bravo_core/ (Rust crate, compiled via maturin → PyO3 .so)
│
├── SignalProcessor
│   ├── compute_ema(prices, period) → [f64]          ~20μs for 200 bars
│   ├── compute_rsi(prices, period) → [f64]
│   ├── compute_atr(H, L, C, period) → [f64]
│   ├── find_support_resistance(closes) → (f64, f64)  14μs swing detection
│   └── detect_divergence(closes, rsi) → bool
│
├── ExecutionPipeline
│   ├── Lock-free MPSC order queue (crossbeam)
│   ├── Priority: CLOSE > MODIFY > ENTRY
│   └── submit() → 0.46μs
│
├── TickEngine
│   ├── ingest_json(symbol, candle_json)              60μs / 100 candles
│   ├── Ring buffer per asset (500 candle capacity)
│   └── snapshot() → dict per asset
│
├── OrderBookAnalyzer
│   └── compute_imbalance(bid_vol, ask_vol) → (ratio, extreme, direction)  0.21μs
│
└── NanoTracker
    ├── record(stage, start_ns)
    ├── report() → {stage: {p50, p95, p99}}
    └── 0.29μs per record
```

Python fallback: `core/rust_bridge.py` provides identical interface using pure Python.

---

## 8. Telegram Intelligence Pipeline

```
Telethon Userbot
  └── telegram/listener.py
        └── listens to configured private channels
              └── writes to: data/db/telegram_intel.db
                    [messages table: message_id, chat_id, content, image_path]

telegram/extractor.py (background loop, 10s interval)
  ├── reads: messages with no matching signal
  ├── injects: market context from DirectDataFeed + Rust SignalProcessor
  ├── calls: MLX local inference (Llama-3-8B-Instruct-4bit)
  ├── parses: {is_signal, action, asset, entry, sl, tp, tp2, tp3, confidence}
  ├── fingerprints: MD5(asset+action+entry+sl) for duplicate detection
  └── writes: signals table with status=PENDING_REVIEW

telegram/analyzer.py (background loop, 30s interval)
  ├── reads: signals WHERE ai_rating='PENDING_ANALYSIS'
  ├── applies: heuristic spam filter (VIP, guaranteed, 100% win rate)
  ├── calls: MLX local inference for quality evaluation
  ├── evaluates: R:R, SL tightness, TP realism, market alignment
  └── updates: status → APPROVED | REJECTED | ERROR

engine.py:_process_telegram_signals()
  ├── reads: signals WHERE status='QUEUED_FOR_EXECUTION'
  ├── routes: to all accounts in AccountManager
  ├── splits: total lot across TP1/TP2/TP3
  └── updates: status → EXECUTED | PARTIAL_FAIL
```

---

## 9. Dashboard Architecture

```
FastAPI (dashboard/fastapi_server.py) on :8000
├── GET /api/engine-state          ← Running state, cycle count, decisions
├── GET /api/decisions             ← Latest ATLAS decisions per asset
├── GET /api/performance           ← Win rate, Sharpe, session metrics
├── GET /api/intelligence          ← News, sentiment, macro, microstructure contexts
├── GET /api/account               ← Balance, equity, positions
├── GET /api/brains                ← Active brain states
├── POST /api/brain/toggle         ← Enable/disable intelligence modules
├── POST /api/engine/stop-resume   ← Emergency stop/resume
├── GET /api/latency               ← Pipeline latency stats
├── WS /ws/state                  ← Real-time push (injected broadcast fn)
└── Bearer token auth on all POST routes

Next.js 15 (frontend/) on :3000
├── Glassmorphism trader cockpit
├── Zustand state store
├── Real-time WebSocket connection to :8000
├── Components: MarketPanel, PositionPanel, TelegramPanel
├── AI Training Control Center (brain toggles, param sliders)
├── System health monitor + latency display
├── RuleEditor.tsx + AccountManager.tsx (prop firm compliance)
└── api.ts centralized API URL config

FastMCP SSE (mcp_server.py) on :8080 (optional --mcp flag)
├── Python tools: get_account_state, place_market_order, modify_position...
└── Rust tools: fast_indicators, market_snapshot, orderbook_analysis, latency_report
```

---

## 10. Data Persistence Architecture

```
data/bravo_memory.db  (SQLite WAL mode)
├── trades             ← All executed trades (full lifecycle)
├── strategy_versions  ← Parameter snapshots (Darwinian evolution)
├── performance_sessions ← Session-level aggregates
├── adjustments        ← Self-improvement changes with reasons
└── regime_history     ← Market regime classifications

data/db/telegram_intel.db  (SQLite)
├── messages           ← Raw Telegram messages
└── signals            ← Extracted + analyzed signals

data/logs/bravo.log    ← Rotating text log
data/logs/diary.jsonl  ← Per-trade JSONL audit trail
decisions.jsonl        ← Decision history

db/init.sql            ← Multi-account schema:
├── accounts           ← cTrader account registry
├── rule_profiles      ← JSON RuleProfile definitions
└── rule_violations    ← Compliance audit log
```

---

## 11. Clean Architecture Layer Map

```
┌────────────────────────────────────────────────────────────┐
│  PRESENTATION  Next.js 15 + TailwindCSS (Glassmorphism)   │
├────────────────────────────────────────────────────────────┤
│  API BOUNDARY  FastAPI REST + WebSocket + Bearer Auth      │
├────────────────────────────────────────────────────────────┤
│  APPLICATION   EventEngine (core/engine.py)                │
│                AccountManager, RuleEngine, SafeMode        │
├────────────────────────────────────────────────────────────┤
│  DOMAIN        ATLAS + SelfImprover + StrategyEvolver      │
│                TradingMemory + TradeAnalyzer + RegimeDetector│
├────────────────────────────────────────────────────────────┤
│  INTELLIGENCE  20x EAs + NewsBrain + Sentiment/Macro/Micro │
├────────────────────────────────────────────────────────────┤
│  INFRA         CTraderExchange + bravo_core (Rust/PyO3)    │
│                MLX (Llama-3) + SQLite + JSONL              │
└────────────────────────────────────────────────────────────┘
```
