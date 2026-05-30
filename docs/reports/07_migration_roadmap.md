# Migration Roadmap

## Phase 1: Cleansing (Current Phase)
- Remove MT5 dependencies, classes, and CLI arguments.
- Strip out unused Perps/Hyperliquid integrations to ensure strict cTrader compliance.

## Phase 2: AI Hybrid Integration
- Install `mlx` and `mlx-lm`.
- Refactor Telegram parser to use local Llama-3/Qwen via MLX.
- Retain Anthropic fallback/strategy generation layer.

## Phase 3: cTrader Hardening
- Optimize the `CTraderExchange` class.
- Ensure robust WebSocket reconnection logic and multi-account handling.

## Phase 4: UI/UX & DevOps
- Dockerize external dependencies via `docker-compose.yml`.
- Ensure React UI handles real-time data seamlessly on macOS.
