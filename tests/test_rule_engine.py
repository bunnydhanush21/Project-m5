import pytest
from core.rule_engine import RuleEngine

def test_rule_engine_validation():
    engine = RuleEngine()

    profile = {
        "risk_rules": {
            "daily_loss_limit_pct": 5.0
        },
        "trading_rules": {
            "allowed_symbols": ["EURUSD", "GBPUSD"]
        }
    }

    account_state = {
        "daily_dd_pct": 2.0,
        "active_positions": []
    }

    signal = {"asset": "EURUSD", "confidence": 80}

    passed, reason = engine.validate(signal, account_state, profile)
    assert passed is True

    signal["asset"] = "XAUUSD"
    passed, reason = engine.validate(signal, account_state, profile)
    assert passed is False
    assert "not in allowed symbols" in reason

    signal["asset"] = "EURUSD"
    account_state["daily_dd_pct"] = 6.0
    passed, reason = engine.validate(signal, account_state, profile)
    assert passed is False
    assert "Daily Loss Limit" in reason
