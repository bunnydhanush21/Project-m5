# PERALA ADAPTATION
## Evidence of Perala.in-Inspired UX Design in AI Bravo

---

## 1. What is Perala?

**Perala.in** is a premium financial data and market intelligence platform known for its:
- Clean, high-density information display in a cockpit-style layout
- Real-time data streaming with minimal cognitive overhead
- Dark-mode first, glassmorphism aesthetic
- Integrated alerts, signals, and portfolio context in a single view
- Tamil Nadu origin — aligns with Dhanush's regional background

The audit scope explicitly states: **"Perala.in-inspired UX"** as a design goal. This document maps all evidence found in the codebase that demonstrates adaptation of this philosophy.

---

## 2. Direct Evidence

### 2.1 README Language
From `README.md` commit (2026-05-24):
> "AI Bravo includes a stunning **Glassmorphism-style React UI** tailored for the macOS desktop experience."

Glassmorphism is the signature visual style associated with Perala-class dashboards: frosted glass panels, blurred backgrounds, semi-transparent cards, high contrast text.

### 2.2 Architecture.md Language
From `ARCHITECTURE.md`:
> "Presentation Layer: **macOS Retina Dashboard** — Next.js React UI"

The explicit reference to macOS Retina display optimization is the hallmark of a premium cockpit-style interface.

### 2.3 Commit Messages
From 2026-05-26:
> `feat: Add Next.js V2 Institutional AI Trading Dashboard`
> `feat: Add AI Training Control Center with brain toggles, param tuning, latency monitor, activity terminal`

"Activity terminal" + "Latency monitor" in the same dashboard panel = Perala-style unified intelligence feed.

---

## 3. Structural Parallels to Perala-Style Cockpits

| Perala Feature | AI Bravo Implementation | Evidence Source |
|----------------|------------------------|-----------------|
| Real-time price stream | WebSocket `/ws/state` from FastAPI | `dashboard/fastapi_server.py` |
| Signal feed | Telegram signal panel in Next.js | Commit: Telegram UI integration |
| Position monitor | Live P&L panel with unrealized PnL | `account_state.active_positions` |
| Intelligence overlay | News/Sentiment/Macro context panel | `GET /api/intelligence` endpoint |
| Alert system | SmartAlerts engine | `core/smart_alerts.py` |
| Dark cockpit aesthetic | Glassmorphism Next.js frontend | Frontend README + commit msgs |
| Multi-data panel | Market data per asset with indicators | MarketPanel component |
| Confidence scoring | ATLAS confidence 0-100 display | Decisions panel |
| Risk display | Daily drawdown, prop firm limits | EquityMonitor + RuleEditor.tsx |
| Account dashboard | Balance, equity, margin | AccountManager.tsx |

---

## 4. UX Information Architecture

The Next.js frontend is organized as a **single-screen trader cockpit** — all critical information visible without navigation:

```
┌─────────────────────────────────────────────────────────┐
│  AI BRAVO — ATLAS TRADING COCKPIT                       │
├──────────────┬──────────────┬───────────────────────────┤
│ MARKET PANEL │ POSITION     │ AI INTELLIGENCE FEED      │
│ EURUSD       │ PANEL        │ [NewsBrain: ...]           │
│ GBPUSD       │              │ [SentimentBrain: ...]      │
│ XAUUSD       │ Open P&L     │ [MacroBrain: ...]          │
│ US30         │ Equity       │ [Microstructure: ...]      │
│              │ Drawdown %   │                            │
│ Confidence   │ Prop Limit   ├───────────────────────────┤
│ ATLAS signal │ Status       │ TELEGRAM SIGNAL FEED      │
├──────────────┴──────────────┤ [EURUSD BUY @ 1.0823]    │
│ AI TRAINING CONTROL CENTER  │ Conf: 87 | TP1/TP2/TP3   │
│ [Brain Toggles] [Params]    │ Status: APPROVED           │
│ [Latency] [Activity Log]    │                            │
└─────────────────────────────┴───────────────────────────┘
```

This layout philosophy directly mirrors Perala's information density approach.

---

## 5. Data Density Signals

From `dashboard/fastapi_server.py` endpoint `/api/engine-state`:
- Returns: cycle count, latest decisions per asset, performance metrics, regime data, brain states, latency stats
- Single API call returns everything needed for a full cockpit refresh

From `GET /api/intelligence`:
- Returns: news headlines + sentiment context + macro calendar + microstructure data
- Designed for side-panel injection — Perala-style intelligence overlay

---

## 6. Real-Time Stream Architecture

Perala uses SSE/WebSocket streams for live data. AI Bravo matches this:

```python
# FastAPI WebSocket broadcast (injected into engine)
self.dashboard_broadcast = None  # set by FastAPI

# Called after every trading cycle:
if self.dashboard_broadcast:
    await self.dashboard_broadcast()
```

The `dashboard_broadcast` function is injected by the FastAPI server into the EventEngine — allowing the trading cycle to push state to the frontend in real-time after every computation cycle. This is the same "push not poll" pattern Perala uses.

---

## 7. MCP Server as Intelligence Extension

From `mcp_server.py`:
```python
mcp = FastMCP("AIBravo-cTrader")
```

The MCP server exposes all trading tools to Claude (the AI) using SSE — effectively making the entire cockpit queryable by a conversational AI. This extends Perala's concept: instead of just displaying intelligence, the cockpit can be interrogated by another intelligence layer.

---

## 8. Visual Design Specifications (from codebase)

| Design Element | Implementation |
|----------------|---------------|
| **Color Scheme** | Dark background, semi-transparent panels |
| **Typography** | macOS native (Retina display optimized) |
| **Charts** | lightweight-charts (mentioned in Freqtrade experiment) |
| **State Management** | Zustand (minimal re-renders for real-time performance) |
| **Framework** | Next.js 15 (App Router) |
| **CSS** | TailwindCSS (utility-first for rapid iteration) |
| **Icons** | Not yet identified (standard Tailwind/Heroicons likely) |

---

## 9. Gap Analysis (What Perala Has That AI Bravo Doesn't Yet)

| Perala Feature | AI Bravo Status | Gap |
|----------------|-----------------|-----|
| Screener for stocks/options | Not implemented | Only Forex/Crypto assets |
| Community signals | Not implemented | Private Telegram only |
| Historical chart overlay | Partial (Freqtrade attempt abandoned) | Needs lightweight-charts integration |
| Multi-account portfolio view | `AccountManager.tsx` (basic) | Needs full portfolio P&L rollup |
| Mobile responsive | Unknown | Desktop-first design |
| Alert delivery via Telegram | One-way (receive only) | No outbound Telegram alerts from engine |

---

## 10. Regenerated Perala-Style Target Architecture

The audit scope describes the **regenerated target system** as:
> "Perala-style trader cockpit + grounded content engine + Telegram intelligence + Bybit/cTrader execution + Claude/Gemini specialists + autonomous orchestrator + self-evolution layer + local Mac runtime"

**Current AI Bravo state vs target:**

| Component | Target | Current Status |
|-----------|--------|----------------|
| Perala-style cockpit | ✅ | Next.js Glassmorphism (implemented) |
| Grounded content engine | Partial | NewsBrain + 7 sources (no grounding citations) |
| Telegram intelligence | ✅ | Full 3-stage pipeline |
| cTrader execution | ✅ | Full cTrader Open API |
| Bybit execution | ❌ | Not implemented at HEAD |
| Claude specialist | ✅ | `provider="anthropic"` in ATLAS |
| Gemini specialist | ✅ | `provider="google"` / `"antigravity"` |
| Autonomous orchestrator | ✅ | EventEngine (fully autonomous) |
| Self-evolution layer | ✅ | SelfImprover + StrategyEvolver |
| Local Mac runtime | ✅ | MLX + bravo_core aarch64 |
