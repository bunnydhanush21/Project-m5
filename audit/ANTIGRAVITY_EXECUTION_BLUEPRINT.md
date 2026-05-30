# ANTIGRAVITY EXECUTION BLUEPRINT
## Google Antigravity 2.0 Integration — Evidence & Implementation Guide

---

## 1. What is Antigravity?

**Google Antigravity** (referenced in the codebase as `google.antigravity`) is Google's experimental multi-agent orchestration SDK that extends Gemini with:

- **Subagent spawning**: An agent can autonomously create specialized sub-agents during reasoning
- **Structured output enforcement**: Typed response schemas via Pydantic models
- **Native tool use**: Agents can call tools, search, and compute
- **Local agent config**: Runs via API key, not a cloud deployment

In AI Bravo, Antigravity is used as an alternative ATLAS execution path where the AI itself orchestrates its own analysis team.

---

## 2. Evidence of Antigravity in the Codebase

### 2.1 Provider Registration (ai/atlas_agent.py:51-71)

```python
SUPPORTED_PROVIDERS = (
    "openai",
    "anthropic",
    "google",
    "apifreellm",
    "groq",
    "antigravity",    # ← Explicitly listed
    "mlx",
)

self._model = (
    model or {
        "openai": "gpt-4o",
        "anthropic": "claude-sonnet-4-20250514",
        "google": "gemini-2.5-pro",
        "groq": "llama3-70b-8192",
        "antigravity": "gemini-2.5-pro",    # ← Uses Gemini 2.5 Pro
        "mlx": "mlx-community/Llama-3-8B-Instruct-4bit",
    }.get(self.provider, "gpt-4o")
)
```

### 2.2 Structured Output Schema (ai/atlas_agent.py:32-42)

```python
class TradeDecision(pydantic.BaseModel):
    asset: str
    action: str
    confidence: float
    sl_pct: float = 0.015
    tp_pct: float = 0.03

class AtlasResponse(pydantic.BaseModel):
    trade_decisions: list[TradeDecision]
    reasoning: str
```

These Pydantic models are passed to Antigravity's `response_schema` parameter — the SDK enforces that the output matches this schema exactly.

### 2.3 The _call_antigravity Method (ai/atlas_agent.py)

```python
def _call_antigravity(self, user_prompt: str) -> str:
    from google.antigravity import Agent, LocalAgentConfig, types
    import asyncio
    import json

    async def _run_agent():
        config = LocalAgentConfig(
            model=self._model,                          # gemini-2.5-pro
            system_instruction=self.system_prompt,      # Full ATLAS prompt
            response_schema=AtlasResponse,              # Pydantic enforcement
            api_key=os.getenv("GEMINI_API_KEY"),
            capabilities=types.CapabilitiesConfig(
                enable_subagents=True                   # KEY: subagent spawning
            ),
        )
        async with Agent(config) as agent:
            response = await agent.chat(user_prompt)
            structured_data = await response.structured_output()
            return json.dumps(structured_data)

    return asyncio.run(_run_agent())
```

### 2.4 Antigravity Dispatch in predict_full (ai/atlas_agent.py)

```python
async def predict_full(self, account_state, market_data, assets):
    if self.provider == "antigravity":
        # Delegate entirely to native Antigravity multi-agent orchestration
        user_prompt = build_user_prompt(...)
        prompt = (
            f"You are the ATLAS Trader Executive. You have the ability to spawn subagents.\n"
            f"You MUST spawn a Technical Analyst subagent and a Sentiment Analyst subagent to "
            f"gather intelligence before making your final decision.\n\n"
            f"{user_prompt}"
        )
        raw_response = await asyncio.to_thread(self._call_antigravity, prompt)
    else:
        # Manual multi-agent: Tech Analyst + Sentiment Analyst + Bull/Bear + Executive
        ...
```

---

## 3. How Antigravity Changes the Architecture

### Without Antigravity (standard providers)

```
ATLAS.predict_full()
├── Thread 1: _run_technical_analyst() → LLM call (Groq fast-path)
├── Thread 2: _run_sentiment_analyst() → LLM call
├── Sequential: _run_bull_bear_debate() → LLM call
└── Sequential: _run_trader_consensus() → LLM call (final JSON)
```

**4 LLM calls** per cycle, manually orchestrated by Python code.

### With Antigravity

```
ATLAS.predict_full() [antigravity path]
└── LocalAgent(gemini-2.5-pro, enable_subagents=True)
    └── agent.chat(ATLAS_PROMPT + user_prompt)
        ├── [Agent auto-spawns] Technical Analyst subagent
        │   └── Analyzes market data, returns technical report
        ├── [Agent auto-spawns] Sentiment Analyst subagent
        │   └── Analyzes news/sentiment, returns sentiment report
        ├── [Agent synthesizes] Bull/Bear debate internally
        └── [Agent returns] structured_output(AtlasResponse)
```

**1 agent invocation** that self-orchestrates its own subagents. Google's infrastructure manages the subagent lifecycle.

---

## 4. Antigravity vs Manual Orchestration: Trade-offs

| Dimension | Manual (standard) | Antigravity |
|-----------|------------------|-------------|
| Control | Explicit code control | Delegated to SDK |
| Subagent count | Fixed (2 analysts + debate + executive) | Dynamic, agent decides |
| Cost | 4 API calls × token cost | 1 invocation (Google bills internally) |
| Latency | 4 × LLM round-trip | 1 invocation (parallel internally) |
| Reliability | Full Python control | Dependent on Antigravity SDK stability |
| Output typing | Manual JSON parsing + error handling | Pydantic enforcement via SDK |
| Reasoning depth | Fixed pipeline | Agent can reason about when to spawn more |
| Observability | Full logging of each step | Black box within agent |

---

## 5. Activation Instructions

### Environment Setup

```bash
# .env
LLM_PROVIDER=antigravity
LLM_MODEL=gemini-2.5-pro
GEMINI_API_KEY=your_gemini_api_key_here
```

### Runtime Activation

```bash
python main.py --mode ctrader --provider antigravity --model gemini-2.5-pro
```

Or via the dashboard's AI provider panel (if provider switching is exposed via API).

### SDK Installation

```bash
# Not yet in requirements.txt — needs to be added:
pip install google-antigravity
```

**Note:** `google-antigravity` is an experimental SDK. At the time of the audit, it is imported directly from `google.antigravity` — this package name may change as Google stabilizes the product.

---

## 6. Antigravity Prompt Engineering

When Antigravity is active, the prompt explicitly instructs the agent to use its subagent capability:

```
"You are the ATLAS Trader Executive. You have the ability to spawn subagents.
You MUST spawn a Technical Analyst subagent and a Sentiment Analyst subagent to
gather intelligence before making your final decision."
```

This is a **mandatory subagent spawn instruction** — the agent is not allowed to answer without first spawning the two specialist subagents. This ensures the same analytical coverage as the manual 4-step pipeline.

---

## 7. Structured Output Enforcement

The `response_schema=AtlasResponse` parameter forces the output to match exactly:

```python
class AtlasResponse(pydantic.BaseModel):
    trade_decisions: list[TradeDecision]   # Required: list of decisions
    reasoning: str                          # Required: explanation

class TradeDecision(pydantic.BaseModel):
    asset: str                             # e.g. "EURUSD"
    action: str                            # "buy" | "sell" | "hold"
    confidence: float                      # 0-100
    sl_pct: float = 0.015                  # Stop loss %
    tp_pct: float = 0.03                   # Take profit %
```

If the model tries to return malformed JSON or extra fields, the SDK rejects and retries. This eliminates the `_parse_response()` error handling needed for standard providers.

---

## 8. Integration Points with AI Bravo Pipeline

```
EventEngine._run_cycle()
  └── atlas.predict_full(account_state, market_data, assets)
        └── [if antigravity]
              └── _call_antigravity(user_prompt)
                    ├── Passes: full ATLAS system prompt (regime, EA consensus,
                    │          sentiment, macro, microstructure, NorthStar)
                    ├── Passes: live market data per asset (OHLCV + indicators)
                    ├── Passes: account state (balance, positions, PnL)
                    └── Returns: JSON → parsed by _parse_full_response()
                          └── PreTradeValidator gates each decision
                                └── Approved → order execution
```

The Antigravity path is fully integrated — the output flows through the same `_parse_full_response()` and `PreTradeValidator` gates as all other providers.

---

## 9. Recommended Production Configuration

For **Antigravity as primary ATLAS provider**, the recommended config:

```env
LLM_PROVIDER=antigravity
LLM_MODEL=gemini-2.5-pro
GEMINI_API_KEY=<key>
GROQ_API_KEY=<key>   # Groq still used as Technical Analyst fast-path fallback
```

**Why keep Groq:** The manual pipeline uses Groq as a fast-path for Technical Analyst calls. Antigravity doesn't use this path — but having Groq available allows the engine to fall back to the manual pipeline if Antigravity is unavailable.

---

## 10. Future Antigravity Expansion Opportunities

| Opportunity | Implementation |
|-------------|---------------|
| More specialist subagents | Spawn: Risk Analyst, Execution Optimizer, EA Decoder subagents |
| Tool integration | Give subagents access to Rust bravo_core tools via MCP |
| Memory injection | Feed NorthStar/KnowledgeBase directly as agent memory |
| Multi-model subagents | Technical Analyst → Gemini Flash (fast), Executive → Gemini Pro |
| Persistent agent sessions | Reuse agent across cycles for accumulated context |
| Agent self-critique | Add a "Devil's Advocate" subagent to challenge every BUY/SELL |

---

## 11. Antigravity vs Claude Agent SDK Comparison

AI Bravo already supports Claude (Anthropic) as a provider. The relationship between Antigravity and Claude can be modeled as:

| Aspect | Google Antigravity | Claude (Anthropic provider) |
|--------|-------------------|------------------------------|
| Base model | Gemini 2.5 Pro | claude-sonnet-4-20250514 |
| Subagent capability | Native (enable_subagents=True) | Requires manual orchestration |
| Structured output | Pydantic schema enforcement | Manual JSON parsing |
| Local execution | Via GEMINI_API_KEY | Via ANTHROPIC_API_KEY |
| Speed | Gemini Flash sub-agents possible | Groq fast-path for analysts |
| MCP integration | Possible via tool registration | Full MCP server at :8080 |

For **deepest AI capability**, a hybrid is possible: use Claude via MCP for tool-augmented reasoning (Rust indicators, live price fetching) while using Antigravity for the multi-agent deliberation architecture.
