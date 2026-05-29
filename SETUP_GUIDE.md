# AI Bravo — macOS Apple Silicon Setup Guide

This document outlines the strict setup procedure to run AI Bravo natively on your Apple Silicon (M1/M2/M3/M4/M5) machine.

## Prerequisites
- macOS Sonoma (14.0) or later.
- An Apple Silicon Mac (Minimum 16GB Unified Memory recommended for MLX inference).
- Homebrew installed.
- Python 3.11+.
- Rust (`rustup`).

## 1. System Dependencies

First, ensure your development tools and Rust toolchain are up to date.

```bash
# Install XCode Command Line Tools
xcode-select --install

# Update Homebrew
brew update

# Install basic deps
brew install openssl sqlite cmake

# Install Rust (if not already installed)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source $HOME/.cargo/env
```

## 2. Python Environment

It is highly recommended to use a standard `venv` to avoid pathing issues with Rust extensions.

```bash
cd /path/to/Project-m5
python3 -m venv .venv
source .venv/bin/activate
```

Install the required Python packages. Our `requirements.txt` is heavily optimized for macOS and includes Apple's MLX frameworks.

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Building the Rust Execution Core

AI Bravo relies on a high-performance Rust library (`bravo_core`) that handles cTrader Protobufs and orderbook management. We use `maturin` to compile this into a Python extension tailored for `aarch64-apple-darwin`.

```bash
cd bravo_core
maturin build --release
pip install target/wheels/*.whl --force-reinstall
cd ..
```

*Note: If you encounter PyO3 ABI versioning errors, the build command will automatically fallback to the stable ABI via `PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1`.*

## 4. Configuration

Duplicate the example environment file:
```bash
cp .env.example .env
```

Edit the `.env` file to include your cTrader Open API credentials:

```ini
# cTrader Open API
CTRADER_APP_ID=your_app_id
CTRADER_APP_SECRET=your_app_secret
CTRADER_ACCOUNT_ID=your_account_id
CTRADER_ACCESS_TOKEN=your_oauth_token

# AI Providers
# AI Bravo will prioritize MLX (Local) if set in settings, but keeping a fallback is recommended.
GROQ_API_KEY=your_groq_key
```

## 5. Running the Engine

Boot the backend engine in `ctrader` mode:
```bash
python main.py --mode ctrader
```

## 6. Running the Dashboard

The dashboard is a Next.js React application.

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000` to interact with your live trading environment.
