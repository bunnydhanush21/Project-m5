# PROJECT PROFILE
## AI Bravo — Evidence-Based GitHub Forensic Audit
**Repository:** `bunnydhanush21/Project-m5`
**Audit Date:** 2026-05-30
**Auditor:** Claude Code (Sonnet 4.6)

---

## 1. Identity

| Field | Value |
|-------|-------|
| **Project Name** | AI Bravo |
| **Codename** | Project M5 |
| **Owner** | Dhanush (bunnydhanush21) |
| **Platform** | macOS Apple Silicon — MacBook Pro M5 |
| **Runtime Type** | Local-only, private, fully offline-capable |
| **Repository** | github.com/bunnydhanush21/Project-m5 |
| **Primary Language** | Python 3.11+ |
| **Secondary Language** | Rust (bravo_core), TypeScript (Next.js frontend) |
| **First Commit** | 2026-04-22 |
| **Latest Commit** | 2026-05-29 |
| **Total Commits (audited)** | 35 |
| **Active Branches** | `main`, `refactor/ctrader-mlx-native-10013345455947793846` |

---

## 2. Mission Statement (from codebase evidence)

AI Bravo is a **private, autonomous, self-improving AI trading workstation** designed exclusively for one operator (Dhanush) running on a MacBook Pro M5. Its core mission:

- **Execute trades** on cTrader (Forex/CFDs) via cTrader Open API
- **Parse intelligence** from private Telegram channels using local LLM inference
- **Reason about markets** using the ATLAS multi-agent LLM orchestration system (Claude, Gemini, GPT-4, local MLX Llama-3)
- **Improve itself** autonomously via a Darwinian strategy evolution loop
- **Protect capital** under prop-firm rules (FundingPips, daily 5% / total 10% drawdown limits)

---

## 3. Repository Topology

```
Project-m5/
├── main.py                    # Entry point — boots all subsystems
├── config_loader.py           # YAML/env config unifier
├── mcp_server.py              # FastMCP SSE server (Claude tool-calling bridge)
├── requirements.txt           # 30+ pinned dependencies
├── .env.example               # All API keys documented
├── Dockerfile                 # ARM64/Mac virtiofs compatible
├── docker-compose.yml         # External services only
│
├── core/                      # Event engine & orchestration
│   ├── engine.py              # 37KB — Central EventEngine (all async tasks)
│   ├── account_manager.py     # Multi-account cTrader routing
│   ├── rule_engine.py         # JSON RuleProfile validator
│   ├── equity_monitor.py      # Trailing daily peak drawdown
│   ├── event_log.py           # Append-only JSONL audit trail
│   ├── heartbeat.py           # 30-min AI self-check
│   ├── safe_mode.py           # Emergency kill switch
│   ├── rust_bridge.py         # Rust import with Python fallback
│   ├── signal_pipeline.py     # Signal deduplication + validation
│   ├── smart_alerts.py        # Alert engine
│   └── ranking_db.py          # XLSX strategy ranking database
│
├── ai/                        # All AI/ML intelligence modules
│   ├── atlas_agent.py         # 25KB — ATLAS LLM orchestrator
│   ├── atlas_prompt.py        # 25KB — System prompts + 10 frameworks
│   ├── self_improver.py       # 20KB — Autonomous parameter adjustment
│   ├── strategy_evolver.py    # 19KB — Darwinian strategy variation
│   ├── memory.py              # 24KB — SQLite persistent memory
│   ├── ea_strategy_intelligence.py # 24KB — 20 EA decoder ensemble
│   ├── confidence_scorer.py   # 18KB — Probabilistic EV scoring
│   ├── quant_intelligence.py  # 20KB — Monte Carlo + validation
│   ├── news_brain.py          # 23KB — 7+ news sources
│   ├── regime_detector.py     # ADX/ATR regime classification
│   ├── sentiment_brain.py     # Fear & Greed Index
│   ├── macro_brain.py         # FXStreet calendar
│   ├── microstructure_brain.py # Order book imbalance
│   ├── trade_analyzer.py      # 18KB — Win rate, Sharpe, degradation
│   ├── execution_optimizer.py # Spread/slippage optimization
│   ├── north_star.py          # Obsidian-inspired persistent context
│   ├── knowledge_base.py      # Contradiction reconciliation
│   ├── skill_registry.py      # Brain toggle registry
│   ├── position_sizer.py      # Kelly Criterion + prop-firm aware
│   ├── pattern_detector.py    # Hybrid Rust/Python chart patterns
│   ├── pretrade_validator.py  # Pre-trade compliance gate
│   ├── response_cache.py      # LLM response TTL cache
│   ├── model_monitor.py       # Model drift detection
│   ├── timeframe_analyzer.py  # Multi-TF confluence
│   └── models.py              # RandomForest + Ensemble fallback
│
├── trading/                   # Exchange connectivity
│   ├── ctrader_client.py      # cTrader Open API (Twisted + Protobuf)
│   ├── exchange_api.py        # BravoExchange abstraction
│   ├── position_manager.py    # BE automation + partial TP + ATR trailing
│   ├── paper_exchange.py      # Paper/sandbox trading mode
│   ├── data_feed.py           # Multi-TF candle feed
│   └── trade_history.py       # SQLite trade lifecycle
│
├── telegram/                  # Telegram intelligence pipeline
│   ├── listener.py            # Telethon channel watcher
│   ├── extractor.py           # MLX-powered signal extractor
│   ├── analyzer.py            # MLX-powered signal analyzer
│   ├── deduplicator.py        # Cross-channel duplicate detection
│   ├── db.py                  # SQLite messages + signals tables
│   └── market_intel.py        # Market context injector
│
├── bravo_core/                # Rust PyO3 execution module
│   ├── Cargo.toml             # bravo_core v0.1.0
│   └── src/
│       ├── lib.rs             # PyO3 module registration
│       ├── signal_processor.rs # EMA, RSI, ATR, swings, divergence
│       ├── execution_pipeline.rs # Lock-free MPSC order queue
│       ├── tick_engine.rs     # Zero-copy JSON candle ingestion
│       ├── orderbook.rs       # Imbalance detection
│       └── latency.rs         # Nanosecond NanoTracker
│
├── dashboard/                 # Python backend API
│   └── fastapi_server.py      # 24KB — REST + WebSocket endpoints
│
├── frontend/                  # Next.js React UI
│   ├── package.json           # Next.js 15, TailwindCSS, Zustand
│   └── src/                   # Glassmorphism trader cockpit
│
├── backtesting/               # Backtest engine (cross-asset)
├── risk/                      # Risk profiles
├── data/                      # Logs, SQLite DBs
├── db/                        # SQL schema (init.sql)
├── docs/                      # Extended documentation
├── tests/                     # pytest-asyncio test suite
└── scripts/                   # Utilities (Telethon login, PDF generator)
```

---

## 4. Dependency Stack (requirements.txt forensics)

### AI / LLM
| Package | Role |
|---------|------|
| `openai>=1.30` | GPT-4o provider |
| `anthropic>=0.40` | Claude Sonnet/Opus provider |
| `google-genai>=1.0` | Gemini 2.5 Pro + Antigravity SDK |
| `mlx>=0.14` | Apple Silicon local inference |
| `mlx-lm>=0.14` | MLX model loading + generation |
| `scikit-learn>=1.5` | RandomForest ensemble fallback |
| `fastmcp>=2.0` | MCP server for Claude tool-calling |

### Exchange / Trading
| Package | Role |
|---------|------|
| `ctrader-open-api>=0.2` | cTrader Protobuf client |
| `twisted>=24.3` | Async TCP reactor for cTrader |
| `protobuf==3.20.1` | Pinned for cTrader compatibility |
| `hyperliquid-python-sdk>=0.4` | Perps mode (secondary) |
| `telethon>=1.36` | Telegram userbot |

### Data / Performance
| Package | Role |
|---------|------|
| `pandas>=2.2` | Candle manipulation |
| `numpy>=1.26` | Numerical core |
| `numba>=0.60` | JIT for fast feature computation |
| `fastapi>=0.115` | Dashboard REST/WS |
| `uvicorn[standard]` | ASGI server |
| `pydantic>=2.0` | Typed config + validation |

---

## 5. Environment Variables Map (.env.example)

| Variable | Purpose |
|----------|---------|
| `BRAVO_MODE` | Trading mode (`ctrader`) |
| `CTRADER_CLIENT_ID/SECRET/ACCESS_TOKEN/ACCOUNT_ID` | cTrader Open API auth |
| `CTRADER_ENVIRONMENT` | `live` or `demo` |
| `PROP_FIRM` | e.g. `fundingpips` |
| `LLM_PROVIDER` | `google` / `openai` / `anthropic` / `groq` / `mlx` |
| `LLM_MODEL` | e.g. `gemini-2.5-pro` |
| `GOOGLE_API_KEY` / `GEMINI_API_KEY` | Google AI credentials |
| `OPENAI_API_KEY` | OpenAI credentials |
| `ANTHROPIC_API_KEY` | Anthropic credentials |
| `GROQ_API_KEY` | Groq fast inference |
| `BRAVO_API_TOKEN` | Dashboard bearer auth |
| `TELEGRAM_API_ID` / `TELEGRAM_API_HASH` | Telethon userbot auth |

---

## 6. Collaborator Activity Evidence

| Actor | Role | Commits |
|-------|------|---------|
| **Dhanush** (bunnydhanush21) | Owner, principal architect, reverter | ~15 |
| **google-labs-jules[bot]** | AI co-developer (Jules AI) | ~18 |
| **GitHub** (web-flow) | PR merge bot | 2 |

**Key pattern:** Jules bot writes feature branches; Dhanush merges, reverts broken code, and pushes architectural redesigns directly from his MacBook Pro.

---

## 7. Note on Telegram_Alpha_Bot

The repository `bunnydhanush21/Telegram_Alpha_Bot` was listed in the audit scope but is **not configured for this session** — access was denied at the GitHub MCP layer. All Telegram intelligence evidence was sourced from the `telegram/` module inside `Project-m5`, which is a self-contained, mature pipeline integrated directly into the main trading engine.
