# Critical Issues Matrix

| Category | Issue Description | Severity | Recommendation |
| :--- | :--- | :--- | :--- |
| **Architecture** | `main.py` is bloated and tightly coupled with multiple execution modes (MT5, Perps, cTrader). | High | Remove MT5/Perps. Refactor into clean, config-driven service initializers. |
| **Performance** | Telegram signal extraction relies on cloud LLMs, causing unacceptably high latency for execution. | High | Migrate low-latency NLP parsing to local `mlx-lm` using Apple Silicon Unified Memory. |
| **Dependencies** | MT5 dependencies and Windows-specific logic pollute the macOS-native goal. | High | Complete removal of MT5 and Windows-specific bridges. |
| **Concurrency** | Mix of synchronous machine learning tasks and async WebSocket handlers could block the event loop. | Medium | Offload ML inference to separate ThreadPool/ProcessPool executors or use `asyncio.to_thread`. |
| **Code Quality** | Dead code and unused placeholders likely exist within the multi-mode exchange implementations. | Medium | Audit `trading/` directory and prune unused exchange interfaces. |
