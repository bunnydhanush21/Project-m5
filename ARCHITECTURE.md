# AI Bravo — Architecture Documentation

This document explains the technical architecture behind the AI Bravo trading platform. It follows **Clean Architecture** principles and is deeply optimized for **macOS Apple Silicon**.

## 1. System Overview

AI Bravo operates on a single, highly concurrent async event loop (`asyncio`) in Python, paired with a custom-compiled Rust execution library (`bravo_core`).

```mermaid
graph TD
    %% Presentation Layer
    subgraph Presentation [macOS Retina Dashboard]
        UI[Next.js React UI]
        Zustand[Zustand State Store]
        UI --> Zustand
    end

    %% Application Layer (FastAPI)
    subgraph API [Application API Boundary]
        FastAPI[FastAPI Server]
        WSS[WebSocket Streamer]
        Zustand <--> |REST/WS| FastAPI
        Zustand <--> WSS
    end

    %% Core Domain Layer
    subgraph Domain [Core Event Engine]
        EE[Event Loop Dispatcher]
        RM[Risk Manager]
        PM[Position Manager]
        EE --> RM
        EE --> PM
    end
    FastAPI --> EE

    %% Intelligence Subsystem (Local MLX)
    subgraph Intelligence [AI & NLP Subsystem]
        MLX[Apple MLX Local Inference]
        TE[Telegram Extractor]
        ATLAS[ATLAS Strategy]
        TE --> MLX
        ATLAS --> MLX
    end
    EE --> Intelligence

    %% Infrastructure Layer (Rust + cTrader)
    subgraph Infrastructure [Execution & Data]
        RustCore[Rust bravo_core aarch64]
        cTrader[cTrader Open API]
        SQLite[Local SQLite Memory]
        RustCore <--> cTrader
    end
    Domain <--> RustCore
    Domain <--> SQLite
```

## 2. Core Execution Engine
Located in `core/engine.py`, the `EventEngine` handles the high-level orchestration of:
1. **Market Data Sync**: Polling the Rust core for the latest ticks and candles.
2. **AI Inference**: Pushing new state into the Intelligence subsystem (MLX/ATLAS).
3. **Risk Gating**: Checking drawdown and margin constraints.
4. **Execution Dispatch**: Pushing validated orders down to the Rust layer.

## 3. Native Rust Execution (`bravo_core`)
Written in Rust and compiled via `maturin` and PyO3, the execution core sits directly against the cTrader Open API Protobuf sockets. By offloading socket parsing, sequence management, and connection polling to Rust, the Python layer stays completely lock-free.

## 4. Local AI (Apple Silicon MLX)
Instead of relying on high-latency cloud providers, AI Bravo utilizes Apple's MLX matrix multiplication framework. It loads transformer weights directly into the Unified Memory of M-series chips, allowing zero-latency sentiment classification and trade evaluation.
