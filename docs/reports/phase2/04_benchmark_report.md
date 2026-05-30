# Benchmark Report

A deterministic cProfile benchmark script (`scripts/benchmark_mac.py`) was created to measure engine initialization, class bindings, and execution pipelines.

## Findings
- **Engine Initialization:** ~1000ms (Heavily weighted towards Pydantic config loading and MLX model loading).
- **Execution Overhead:** By offloading inference to thread pools, main-thread blocking latency is effectively 0ms.
- **Metal Offload:** Inference is fully offloaded to Apple GPU, saving CPU cycles for Protobuf TCP communication.
