# AI Bravo — Developer Onboarding

Welcome to the AI Bravo team. This platform is a highly specialized, local execution environment built for Apple Silicon macOS. 

## 1. Project Organization

- **`/core`**: The Python event loops, state machines, and base interfaces. 
- **`/ai`**: The intelligence pipelines. Includes `ATLASStrategy` which invokes local `mlx-lm` models.
- **`/bravo_core`**: The Rust execution library. Handles Protobuf serialization, raw TCP connections to cTrader, and ultra-low latency parsing.
- **`/telegram`**: NLP agents that listen to incoming streams and parse trading signals out of free text using `mlx-lm`.
- **`/frontend`**: The Next.js dashboard. Uses Zustand for state management and Tailwind for macOS native aesthetics.

## 2. Modifying the Rust Core

If you need to update orderbook logic or cTrader Protobuf messaging, you must modify `bravo_core`.

### Compilation

Always use `maturin` to build the Python extension properly.

```bash
cd bravo_core
maturin build --release
pip install target/wheels/*.whl --force-reinstall
```

### PyO3 Warnings

If you update Rust dependencies and encounter ABI compatibility issues (e.g., Python 3.14 unsupported), ensure you prepend the build command with:
`PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 maturin build --release`

## 3. Extending the Intelligence Pipeline

All models must subclass `StrategyModel` inside `ai/models.py`. 
For new local inference providers, modify the `_call_*` methods inside `ATLASStrategy`.

**Important**: We exclusively use Apple's `mlx` for local inference to guarantee zero-latency execution. Do not merge PRs utilizing `llama.cpp` or generic PyTorch unless strictly necessary for fallback.

## 4. Frontend State

The Next.js app in `/frontend` connects to the FastAPI backend via SSE/WebSockets. 
All global state (portfolio balance, active trades, incoming signals) must be managed inside a Zustand store. Do not rely on React Context for fast-tick state streams.
