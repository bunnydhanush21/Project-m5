import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger("RuleEngine")

class RuleEngine:
    """
    Validates trade signals against dynamic account RuleProfiles.
    """

    def __init__(self):
        pass

    def validate(self, signal: Dict[str, Any], account_state: Dict[str, Any], profile: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validates a trade execution against the account's rule profile.
        Returns (passed: bool, reason: str).
        """
        if not profile:
            return True, "No profile attached"

        risk_rules = profile.get("risk_rules", {})
        trading_rules = profile.get("trading_rules", {})
        ai_rules = profile.get("ai_rules", {})

        asset = signal.get("asset", "")
        confidence = signal.get("confidence", 0)

        # 1. Trading Rules
        allowed_symbols = trading_rules.get("allowed_symbols")
        if allowed_symbols and asset not in allowed_symbols:
            return False, f"TRADING_RULE: {asset} not in allowed symbols."

        blocked_symbols = trading_rules.get("blocked_symbols")
        if blocked_symbols and asset in blocked_symbols:
            return False, f"TRADING_RULE: {asset} is blocked."

        max_concurrent = trading_rules.get("max_concurrent_trades")
        open_positions = account_state.get("active_positions", [])
        if max_concurrent is not None and len(open_positions) >= max_concurrent:
            return False, f"TRADING_RULE: Max concurrent trades ({max_concurrent}) reached."

        # 2. Risk Rules
        daily_dd = account_state.get("daily_dd_pct", 0)
        daily_limit = risk_rules.get("daily_loss_limit_pct")
        if daily_limit and daily_dd >= daily_limit:
            return False, f"RISK_RULE: Daily Loss Limit ({daily_limit}%) exceeded ({daily_dd}%)."

        total_dd = account_state.get("total_dd_pct", 0)
        total_limit = risk_rules.get("max_drawdown_pct")
        if total_limit and total_dd >= total_limit:
            return False, f"RISK_RULE: Total Drawdown Limit ({total_limit}%) exceeded ({total_dd}%)."

        # 3. AI Rules
        min_confidence = ai_rules.get("min_confidence_score")
        if min_confidence and confidence < min_confidence:
            return False, f"AI_RULE: Signal confidence ({confidence}) below minimum ({min_confidence})."

        return True, "Validation Passed"
