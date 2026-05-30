# Remaining Risks

1. **cTrader Rate Limits:** Real-time protobuf streaming is fast but aggressive polling/connections without exponential backoff might trigger API throttling.
2. **MLX Model Drift:** While local Apple Silicon Llama-3 parsing is fast, any major changes in Telegram sender formatting might require the system prompt to be fine-tuned.
3. **Rust Fallback:** Since `bravo_core` was stripped, some deep orderbook imbalance trackers will need to be re-written fully in Python if tick-level accuracy becomes paramount.
