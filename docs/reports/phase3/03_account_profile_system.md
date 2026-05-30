# Account Profile System

The platform dynamically loads JSON-based Rule Profiles to support unlimited account paradigms.

## Example Profile: Strict Prop Firm
```json
{
  "name": "FundingPips Strict Evaluation",
  "risk_rules": {
    "daily_loss_limit_pct": 5.0,
    "max_drawdown_pct": 10.0,
    "max_risk_per_trade_pct": 0.5,
    "max_open_risk_pct": 2.0
  },
  "trading_rules": {
    "allowed_symbols": ["EURUSD", "GBPUSD", "XAUUSD"],
    "max_lot_size": 5.0,
    "max_concurrent_trades": 3,
    "news_blackout_minutes": 15,
    "weekend_holding": false
  },
  "ai_rules": {
    "min_confidence_score": 75,
    "require_multi_tf_confluence": true,
    "allowed_regimes": ["TRENDING", "VOLATILE"]
  }
}
```

## AI Integration
The AI execution engine (ATLAS) fetches these rules before making an inference call, passing them as structured context. This ensures that the generated trading response inherently respects the specific account's parameters (e.g., sizing calculations are bound by `max_risk_per_trade_pct`).
