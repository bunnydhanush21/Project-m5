# LOCAL M5 RUNTIME
## MacBook Pro M5 Native Execution Environment Analysis

---

## 1. Hardware Target

| Attribute | Specification |
|-----------|--------------|
| **Machine** | MacBook Pro M5 |
| **Architecture** | `aarch64-apple-darwin` |
| **Unified Memory** | 16-64GB (Apple Silicon UMA) |
| **Neural Engine** | ANE (Apple Neural Engine) |
| **GPU** | Apple GPU (Metal) |
| **CPU** | Apple M5 (P+E cores, NEON SIMD) |
| **Thermal** | Fanless-capable at AI Bravo workload |

**Evidence from codebase:**
- Commit hostname: `dhanush@Dhanushs-MacBook-Pro.local`
- Requirements: `mlx>=0.14`, `mlx-lm>=0.14` (Apple Silicon only)
- Rust target: `aarch64-apple-darwin` (referenced in bravo_core docs)
- README: "designed exclusively for macOS Apple Silicon (M1/M2/M3/M4/M5)"
- Docker: ARM64/Mac virtiofs compliant

---

## 2. Why Local-Only? (Evidence-Based)

The codebase shows 5 explicit reasons for the local-only design:

1. **Privacy**: All LLM inference runs on-device (MLX Llama-3) — trading decisions never leave the machine
2. **Latency**: "zero-latency local LLM inference" — cloud API round-trips (100-300ms) eliminated
3. **Cost**: "Stop paying API fees and waiting on rate-limits" (README)
4. **Reliability**: No cloud dependency for core execution path
5. **Prop Firm Security**: Trading strategies and prop firm account details never transmitted

---

## 3. Local Inference Stack (MLX)

### Model

```
mlx-community/Llama-3-8B-Instruct-4bit
```

- **Size**: ~4GB (4-bit quantized)
- **Fits in**: 8GB Unified Memory with room for system
- **Inference speed**: ~30-60 tokens/sec on M5 (estimated)
- **Use cases**:
  - ATLAS trading decisions (when `LLM_PROVIDER=mlx`)
  - Telegram signal extraction (extractor.py — always MLX)
  - Telegram signal analysis (analyzer.py — always MLX)

### MLX Inference Pattern

```python
# ai/atlas_agent.py — _call_mlx()

# Model cached in memory after first load:
if self._model not in self._mlx_model_cache:
    model, tokenizer = load(self._model)
    self._mlx_model_cache[self._model] = (model, tokenizer)

# Generate (blocking — called via executor in async context):
response = generate(model, tokenizer, prompt=prompt, max_tokens=4096, verbose=False)
```

**Critical detail:** Model is loaded once and cached in process memory. Subsequent calls are pure inference — no model loading overhead.

### Async MLX Pattern

All MLX calls are offloaded to thread pool to avoid blocking the asyncio event loop:

```python
# telegram/analyzer.py
response_text = await loop.run_in_executor(None, self.atlas._call_mlx, prompt)

# telegram/extractor.py
response_text = await loop.run_in_executor(
    None, lambda: generate(model, tokenizer, prompt=prompt, max_tokens=1024)
)
```

The asyncio event loop handles WebSocket broadcasts, order execution, and data fetching while MLX inference runs in a thread pool.

---

## 4. Rust Execution Core (Native aarch64)

### Compilation

```toml
# bravo_core/Cargo.toml
[lib]
name = "bravo_core"
crate-type = ["cdylib"]

[dependencies]
pyo3 = { version = "0.22", features = ["extension-module"] }
crossbeam = "0.8"
serde = { version = "1.0", features = ["derive"] }
serde_json = "1.0"
```

```bash
# One-time compilation:
cd bravo_core
maturin build --release
pip install target/wheels/*.whl --force-reinstall
```

The `--release` flag enables full LLVM optimization for aarch64 including:
- NEON SIMD vectorization (EMA, RSI, ATR calculations)
- Loop unrolling
- Inlining
- Dead code elimination

### Benchmarks (from commit SHA `8fa26f45`)

| Operation | Rust | Python | Speedup |
|-----------|------|--------|---------|
| Swing detection (200 bars) | 14μs | 1847μs | **130x** |
| Order submission | 0.46μs | ~50μs | **108x** |
| 100-candle ingest | 60μs | ~3ms | **50x** |
| Imbalance calculation | 0.21μs | ~10μs | **47x** |
| Latency record | 0.29μs | ~1μs | **3x** |

### Graceful Python Fallback

```python
# core/rust_bridge.py
try:
    import bravo_core
    # Use Rust SignalProcessor, TickEngine, etc.
except ImportError:
    # Use PythonSignalProcessor with identical API
```

If `maturin build` hasn't been run, the system silently falls back to Python implementations. The trading engine is fully functional without Rust — Rust is a performance enhancement, not a hard dependency.

---

## 5. cTrader Connectivity (No MetaTrader)

The most significant local runtime decision: **zero MetaTrader dependency**.

### Old Stack (removed May 29)
```
MetaTrader5 (Windows DLL via Wine or VM)
  → mt5_api.py (Windows-only Python package)
  → MAC_BRIDGE fallback (yfinance mock)
```

### Current Stack (HEAD)
```
ctrader-open-api (pure Python)
  + twisted (async TCP reactor)
  + protobuf==3.20.1 (Protobuf serialization)
  → CTraderExchange (trading/ctrader_client.py)
  → Native TCP to cTrader servers (no intermediary)
```

**Why this matters for M5:**
- MetaTrader5 requires Windows — runs only under Wine/Parallels on Mac
- `ctrader-open-api` is pure Python, runs natively on any OS
- Twisted provides async TCP without OS-level threading
- Protobuf communication is identical to what MT5 would use internally

---

## 6. Data Persistence (Local SQLite)

All persistence is local SQLite — no cloud database:

```
data/
├── bravo_memory.db      ← Trade history, strategy versions, adjustments
│   └── WAL mode enabled (concurrent read/write safe)
├── db/
│   └── telegram_intel.db ← Telegram messages + signals
└── logs/
    ├── bravo.log         ← Rotating text log
    └── diary.jsonl       ← Per-trade JSONL decisions
```

SQLite in WAL (Write-Ahead Logging) mode allows concurrent reads from the dashboard while the engine writes — no locking required.

---

## 7. Network Footprint (What Leaves the Machine)

| Destination | Purpose | Data Sent |
|-------------|---------|-----------|
| cTrader servers | Order execution + market data | Protobuf orders, credentials |
| Telegram servers | Channel monitoring | Credentials, read-only |
| alternative.me | Fear & Greed Index | None (GET only) |
| FXStreet | Economic calendar | None (GET only) |
| LLM API (if cloud provider) | ATLAS decisions | Candle data, account state |
| Google/OpenAI/Anthropic | Only when cloud LLM used | Market data, no credentials |

When `LLM_PROVIDER=mlx`: **only cTrader and Telegram traffic leaves the machine**.

---

## 8. Process Resource Profile (Estimated M5)

| Resource | Usage | Notes |
|----------|-------|-------|
| **RAM** | 6-12GB | MLX model (4GB) + Python heap + bravo_core |
| **CPU** | 10-30% avg | asyncio event loop, minimal blocking |
| **GPU/Neural Engine** | Used by MLX | Metal acceleration for matrix ops |
| **Disk** | <500MB/day | SQLite + JSONL logs |
| **Network** | Minimal | cTrader heartbeats + market data |
| **Power** | Low-medium | M5 efficiency, no discrete GPU |

---

## 9. Runtime Boot Sequence

```bash
python main.py [--mode ctrader] [--assets EURUSD GBPUSD XAUUSD] [--mcp]
```

```
1. load_dotenv()                           # Load .env
2. CONFIG from config_loader.py            # YAML + env merge
3. AccountManager.add_account()            # Configure cTrader credentials
4. AccountManager.connect_all()            # Establish TCP to cTrader
5. ATLASStrategy(provider, model)          # Initialize LLM + validate API key
6. Initialize all AI subsystems            # 20+ classes instantiated
7. EventEngine(exchange, atlas, ...)       # Wire all subsystems
8. asyncio.run(boot())
   ├── engine.run()                        # All async tasks started
   ├── uvicorn.serve(FastAPI app, :8000)   # Dashboard API
   └── run_mcp_server(:8080)              # (optional)
```

---

## 10. Docker Usage (Minimal)

```yaml
# docker-compose.yml — external services only
services:
  # No trading engine in Docker
  # Only optional external data services if needed
```

The engine itself runs **bare-metal** on macOS. Docker is used only for isolated external services (not identified in current HEAD config). The README explicitly states:

> "Docker only for external components while maintaining pure bare-metal execution capability for Llama-3"

---

## 11. macOS-Specific Optimizations

| Optimization | Evidence |
|-------------|---------|
| MLX Unified Memory (no GPU-CPU copy overhead) | mlx>=0.14 requirement |
| NEON SIMD via Rust release build | bravo_core aarch64 target |
| Metal Performance Shaders via MLX | MLX uses Metal by default |
| Virtiofs for Docker mounts | docker-compose.yml note |
| macOS Retina display UI | Next.js frontend design language |
| App Nap resistant asyncio | uvicorn + asyncio (not GUI app) |
| macOS Sonoma+ requirement | README minimum requirement |

---

## 12. Setup Checklist (from SETUP_GUIDE.md and README)

```bash
# 1. macOS Sonoma+ with M-series chip
# 2. Python 3.11+
python3 -m venv .venv && source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Compile Rust core
cd bravo_core
maturin build --release
pip install target/wheels/*.whl --force-reinstall
cd ..

# 5. Configure .env (copy from .env.example)
cp .env.example .env
# Fill in: CTRADER_*, LLM_PROVIDER, API keys, BRAVO_API_TOKEN

# 6. Install frontend
cd frontend && npm install && cd ..

# 7. Boot engine
python main.py

# 8. Boot dashboard (separate terminal)
cd frontend && npm run dev

# 9. (Optional) Telegram listener
python telegram/listener.py
python telegram/extractor.py
python telegram/analyzer.py
```
