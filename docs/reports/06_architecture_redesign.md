# Architecture Redesign Map

## 1. Clean Architecture Migration
- **Core Engine (`core/engine.py`):** Acts as the central Event Bus.
- **Trading Adapters (`trading/`):** Solely responsible for `cTraderOpenAPI` interactions. All `MT5` and `Paper` modes will be stripped out.
- **AI Intelligence (`ai/`):** Split into two distinct pipelines:
  - `CloudIntelligence`: Async calls to Anthropic Claude Pro for deep analysis and strategy generation.
  - `LocalIntelligence`: High-speed MLX inference for real-time validation and NLP parsing.

## 2. Event-Driven Flow
1. **Tick/Bar Data:** Arrives via cTrader WebSocket -> parsed by Rust Core -> emitted to EventEngine.
2. **Signal Ingestion:** Telegram listener receives message -> Local MLX parses it instantly -> emits `SignalEvent`.
3. **Validation Pipeline:** PreTradeValidator (Local MLX) -> Risk Engine (EquityMonitor) -> Execution Optimizer.
4. **Execution:** Rust Core sends ProtoBuf order to cTrader.
5. **Feedback Loop:** `EventLog` records the trade -> async task sends update to Dashboard WebSocket.
