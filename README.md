# AI Bravo — ATLAS-Powered Trading Agent

## The Whole Idea (Overview)
AI Bravo is an advanced, AI-driven automated trading agent designed for high-performance execution and intelligent market analysis. At its core, it leverages an async EventEngine to orchestrate multiple "AI brains" (Quant, Sentiment, News, Macro) to make probabilistic trading decisions. It is capable of parsing natural language and Telegram-based trading signals, validating them against real-time market microstructure, and executing them with strict risk-management guardrails.

The system features a real-time web dashboard that monitors portfolio state, active positions, and the AI's internal reasoning. It is designed to run locally or deployed to a cloud environment, connecting either directly to a native MetaTrader 5 (MT5) terminal or via a fallback network bridge for non-Windows environments.

## How It Works (Core Mechanics)
AI Bravo is built on an asynchronous, event-driven architecture that separates data ingestion, signal generation, and trade execution into isolated, non-blocking tasks.

### EventEngine & Thread Synchronization
The backbone of the system is `core/engine.py`. When launched via `main.py`, the system creates a unified `asyncio` event loop. This loop runs the central `EventEngine`, which constantly pulls market data, feeds it through the `ATLASStrategy` and AI sub-systems, and pushes actionable trades to an execution queue.

Simultaneously, a Flask/SocketIO dashboard server (`dashboard/server.py`) is spun up in a separate daemon background thread. To prevent thread-locking and ghost-loop issues, the main event loop is exposed globally via `mt5_singleton.loop`. When the dashboard receives HTTP requests or WebSocket commands (e.g., manual buy/sell triggers), it uses `asyncio.run_coroutine_threadsafe` to safely dispatch these commands back into the main execution loop.

### Remote Agents (`text_agent.py` & `telegram_agent.py`)
Agents designed to parse natural language or Telegram messages do not instantiate their own redundant execution environments. Instead, they act as remote clients. For example, `text_agent.py` translates user text into structured JSON via an LLM (OpenAI) and then submits HTTP requests (`/api/execute` or `/api/order`) to the active dashboard API, feeding the main EventEngine organically.

### Execution Routing (`trading/mt5_api.py`)
The system routes execution logic based on the environment:
- **Native MT5:** If the system detects a native, local MetaTrader 5 terminal, orders are routed instantly via the `MetaTrader5` Python package.
- **Bridge Fallback:** If MT5 is missing (e.g., on macOS/Linux), the system enters `MAC_BRIDGE` mode. Here, the Python backend acts as an HTTP/TCP server holding an `orders_to_execute` queue. An Expert Advisor (EA) running inside an isolated MT5 instance polls this bridge to pull and execute the orders. While waiting for the EA, the backend utilizes `yfinance` to simulate real-time data feeds so the AI can continue monitoring the market uninterrupted.

## Architecture Diagram

```mermaid
graph TD
    %% External Inputs
    subgraph Inputs ["External Inputs"]
        A[Telegram Messages] --> |Polling| TA[Telegram Agent]
        B[User CLI] --> |Text Input| TX[Text Agent]
        MD_NATIVE[MT5 NATIVE] -.-> |Direct Socket| MT5_API
        MD_FALLBACK[yfinance] -.-> |REST API| MT5_API
    end

    %% Agent Routing
    TA --> |HTTP POST /api/execute| API
    TX --> |HTTP POST /api/execute| API

    %% Main Application Context
    subgraph AppContext ["AI Bravo Backend (main.py)"]

        %% Dashboard Thread
        subgraph DashboardThread ["Dashboard Daemon Thread"]
            FLASK[Flask Server]
            API[REST Endpoints]
            WS[SocketIO Server]
            FLASK --> API
            FLASK --> WS
        end

        %% Unified Asyncio Loop
        subgraph AsyncLoop ["Unified Asyncio Loop"]
            EE[EventEngine]
            DI[Data Ingestion Task]
            SG[Signal Gen Task]
            EX[Execution Task]
            Q1[(Market Data Queue)]
            Q2[(Signal Queue)]

            EE --> DI
            EE --> SG
            EE --> EX
            DI --> |Raw OHLCV| Q1
            Q1 --> SG
            SG --> |Trade Signals| Q2
            Q2 --> EX

            %% Singleton Loop Bridging
            API --> |run_coroutine_threadsafe| EX
        end

        %% Execution Logic
        subgraph ExecutionEngine ["Execution Module"]
            MT5_API[MT5 API Router]
        end

        EX --> MT5_API
        MT5_API --> |State Updates| WS
        DI --> MT5_API
    end

    %% External Outputs
    subgraph Outputs ["Execution Environments"]
        MT5_API --> |Native calls| MT5_Term[Native MT5 Terminal]
        MT5_API --> |Queues Order| BRIDGE[(Bridge Queue)]
        BRIDGE --> |Polled via HTTP/TCP| MT5_EA[MT5 Expert Advisor]
    end

    %% Frontend
    subgraph Frontend ["Web Dashboard"]
        UI[React / HTML View]
        UI <--> |Live State Updates| WS
    end
```

## Getting Started

1. **Configure Environment:**
   - Copy `.env.example` to `.env` and configure your settings (e.g., `OPENAI_API_KEY`, MT5 credentials).

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the Engine:**
   Run the main entrypoint. This will boot the EventEngine and spawn the dashboard in the background.
   ```bash
   python main.py
   ```

4. **Access the Dashboard:**
   Open a web browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```

5. **Interact via Text Agent:**
   Open a separate terminal window and run the text agent to submit natural language commands to the live engine.
   ```bash
   python text_agent.py
   ```