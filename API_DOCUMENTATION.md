# AI Bravo — REST API Documentation

The AI Bravo backend runs a FastAPI web server on `http://localhost:5000` by default. It provides state management endpoints for the React dashboard.

## 📡 Base URL
`http://localhost:5000/api/v1`

---

## 1. System State

### `GET /system/status`
Returns the current health and status of the EventEngine.

**Response**
```json
{
  "status": "online",
  "mode": "ctrader",
  "ai_provider": "mlx",
  "active_assets": ["EURUSD", "GBPUSD"],
  "uptime_seconds": 3600
}
```

### `POST /system/safe-mode`
Toggles the emergency global Safe Mode, immediately halting all trade execution and closing open positions if configured.

**Request Body**
```json
{
  "enabled": true,
  "close_positions": true
}
```

---

## 2. Trading & Portfolio

### `GET /portfolio/summary`
Returns live drawdown and PnL metrics fetched directly from the cTrader Rust backend.

**Response**
```json
{
  "balance": 100500.25,
  "equity": 100450.00,
  "unrealized_pnl": -50.25,
  "daily_pnl": 500.25,
  "max_daily_drawdown_limit": -5000.0,
  "open_positions": 2
}
```

### `GET /portfolio/positions`
Returns all open positions managed by the execution core.

---

## 3. Telegram Intelligence

### `GET /telegram/signals`
Returns the latest parsed signals extracted by the MLX Local NLP agent.

**Response**
```json
{
  "signals": [
    {
      "id": 1024,
      "asset": "XAUUSD",
      "action": "BUY",
      "entry": 2405.50,
      "sl": 2400.00,
      "tp": 2420.00,
      "confidence": 85.5,
      "status": "PENDING_EXECUTION"
    }
  ]
}
```

---

## 4. WebSockets

### `WS /ws/live`
Streams real-time updates for:
- Price ticks
- Portfolio changes
- New Telegram signals
- AI Confidence scorings

**Message Format**
```json
{
  "type": "TICK",
  "asset": "EURUSD",
  "bid": 1.0850,
  "ask": 1.0851
}
```
