# ╔═══════════════════════════════════════════════════════════╗
# ║                                                           ║
# ║     █████╗ ██╗    ██████╗ ██████╗  █████╗ ██╗   ██╗ ██████╗ ║
# ║    ██╔══██╗██║    ██╔══██╗██╔══██╗██╔══██╗██║   ██║██╔═══██╗║
# ║    ███████║██║    ██████╔╝██████╔╝███████║██║   ██║██║   ██║║
# ║    ██╔══██║██║    ██╔══██╗██╔══██╗██╔══██║╚██╗ ██╔╝██║   ██║║
# ║    ██║  ██║██║    ██████╔╝██║  ██║██║  ██║ ╚████╔╝ ╚██████╔╝║
# ║    ╚═╝  ╚═╝╚═╝    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝   ╚═════╝ ║
# ║                                                           ║
# ║   AI Bravo — macOS Native AI Trading & Intelligence Engine  ║
# ║   High-Performance Rust Core | MLX | Native cTrader Open API║
# ║                                                           ║
# ╚═══════════════════════════════════════════════════════════╝

AI Bravo is a state-of-the-art, high-performance algorithmic trading engine designed **exclusively for macOS Apple Silicon (M1/M2/M3/M4/M5)**. 

Powered by the **ATLAS Strategy Engine** (utilizing Apple MLX for zero-latency local LLM inference) and integrated deeply with **cTrader Open API** via a hyper-optimized Rust execution core, AI Bravo represents the pinnacle of modern, local, and private trading infrastructure.

## 🌟 Key Features

### 1. Pure macOS & Apple Silicon Native
We threw out Windows, Linux, Docker bottlenecks, Wine, and legacy MT5 bridges. The entire execution pipeline is hard-locked and compiled specifically for `aarch64-apple-darwin` utilizing Metal Performance Shaders (MPS) and NEON instructions for maximum throughput.

### 2. Zero-Latency MLX Local Intelligence
Stop paying API fees and waiting on rate-limits. AI Bravo utilizes Apple's `mlx-lm` framework to load quantized Llama-3 and Qwen models directly into your M-series Unified Memory. The engine performs real-time sentiment analysis, multi-timeframe NLP validation, and Telegram signal parsing without ever leaving your machine.

### 3. Native cTrader Open API (Rust Core)
Execution is handled by `bravo_core`, a custom Rust module executing over raw TCP Protobufs to cTrader. This bypasses the need for bloated terminal software, executing trades in under 5 milliseconds.

### 4. Advanced NLP Telegram Extraction
The built-in Telegram listener utilizes local MLX inference to read, parse, rank, and execute trade signals shared in private channels. It detects spam, avoids duplicates, and ranks signals via a proprietary confidence scoring engine.

### 5. Prop-Firm Risk Management
Built-in `EquityMonitor` natively tracks daily drawdown constraints (e.g., 5% daily / 10% total) locally, cutting positions dynamically via the Kelly Criterion sizing model to ensure you never violate funding rules.

---

## 🛠 Documentation Hub

Please refer to the following documents for comprehensive system understanding:
- **[Setup Guide](SETUP_GUIDE.md)**: Detailed instructions on installing MLX, Rust, and configuring your environment.
- **[Architecture Map](ARCHITECTURE.md)**: Deep dive into the Clean Architecture and Event Loop mechanics.
- **[Developer Onboarding](DEVELOPER_ONBOARDING.md)**: Guidelines for extending the system and building custom MLX modules.
- **[API Documentation](API_DOCUMENTATION.md)**: Full REST/WebSocket API specs for the Dashboard server.

---

## 🚀 Quick Start

Ensure you are on macOS Sonoma or later with an Apple Silicon processor.

```bash
# Clone the repository
git clone https://github.com/your-org/ai-bravo.git
cd ai-bravo

# Create a Python 3.11+ environment
python3 -m venv .venv
source .venv/bin/activate

# Install native dependencies (including MLX)
pip install -r requirements.txt

# Compile the Rust execution core using maturin
cd bravo_core
maturin build --release
pip install target/wheels/*.whl --force-reinstall
cd ..

# Boot the engine in cTrader mode
python main.py --mode ctrader
```

---

## 📈 The Dashboard

AI Bravo includes a stunning Glassmorphism-style React UI tailored for the macOS desktop experience.

```bash
cd frontend
npm install
npm run dev
```

Navigate to `http://localhost:3000` to monitor live PnL, view MLX confidence scores, and read incoming Telegram intelligence in real-time.

---

**License**: Proprietary - AI Bravo Trading Systems