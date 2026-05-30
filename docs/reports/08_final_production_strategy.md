# Final Production Strategy

## Architecture Paradigm
The AI Bravo platform now operates exclusively on cTrader Open API, running Python and MLX locally on Apple Silicon for low-latency zero-cost inference. All execution pipelines pass through `bravo_core` (compiled in Rust for `aarch64-apple-darwin`).

## Deployment Instructions
1. **Local Native (Recommended):** Since you require `mlx` which uses Apple Unified Memory and Metal APIs, the absolute fastest execution strategy is to run the Python backend *natively* on your Mac without Docker overhead. Run `python main.py --mode ctrader`.
2. **Dashboard:** You can run the React/Next.js frontend natively via `npm run dev` or `npm run build && npm run start`.
3. **Docker Alternative:** If strict containerization is preferred, ensure `Docker Desktop for Mac` is configured to use the VirtioFS implementation and allocate maximum memory to the ARM64 containers. The `docker-compose.yml` file is configured out of the box.

## Security & Observability
- Keep `TELEGRAM_API_HASH` and `CTRADER_CLIENT_SECRET` strictly in `.env`.
- Monitoring is handled via the `docs/reports/` metrics and the React UI Dashboard.
- `EventLog` persists securely to SQLite.

## AI Execution Map
- `atlas_agent` leverages `mlx-lm` for immediate Telegram parsing, validation, and micro-structure analysis.
- Anthropic Claude 3.5 is conditionally utilized for End-of-Day macro analysis and strategy evolution logic.
