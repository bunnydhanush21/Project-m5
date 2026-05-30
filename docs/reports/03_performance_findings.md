# Performance Findings

## Bottlenecks
1. **Network Latency (Cloud LLMs):** Using OpenAI/Anthropic for real-time Telegram signal parsing and pre-trade validation introduces 500ms - 2000ms latency, which is fatal for high-frequency or fast-execution strategies.
2. **Event Loop Blocking:** Running heavy analytical tasks (like Random Forest inference or complex pandas DataFrame manipulations) directly inside the main `asyncio` event loop blocks WebSocket communication to the frontend and cTrader API.

## Memory Issues
1. **Unbounded Data Structures:** The `TradingMemory` and `EventLog` mechanisms need strict ring-buffer limits to prevent memory leaks over long-running sessions.

## Execution Latency
1. **Python Overhead:** While `bravo_core` uses Rust, the Python-to-Rust bridge needs to be audited to ensure zero-copy or minimal serialization overhead when passing tick data.
