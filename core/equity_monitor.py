import logging
from typing import Dict, Any

log = logging.getLogger("EquityMonitor")

class EquityMonitor:
    """
    Monitors account equity curve for severe drawdowns or consecutive losses.
    Triggers auto-cutoff and modifies position sizes if needed.
    """
    
    def __init__(self, memory=None):
        self.memory = memory
        self.max_drawdown_limit = 5.0  # 5% daily drawdown limit from peak
        self.loss_streak_threshold = 3
        self.recovery_trades_left = 0
        self.daily_high_equity = 0.0
        self.starting_equity = 0.0

    def evaluate(self, account_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate current account state to determine if trading should be halted 
        or position sizing should be restricted.
        """
        # Initialize starting equity
        current_equity = account_state.get("equity", 0)
        if self.starting_equity == 0.0 and current_equity > 0:
            self.starting_equity = current_equity
            self.daily_high_equity = current_equity

        # Track daily high
        if current_equity > self.daily_high_equity:
            self.daily_high_equity = current_equity

        # Calculate drawdown from daily high
        if self.daily_high_equity > 0:
            dd_pct = ((self.daily_high_equity - current_equity) / self.daily_high_equity) * 100
        else:
            dd_pct = 0.0
        
        pnl_pct = account_state.get("session_pnl_pct", 0)
        
        # 1. Check Drawdown Limit (From peak or absolute session start)
        if dd_pct >= self.max_drawdown_limit or pnl_pct <= -self.max_drawdown_limit:
            log.critical(f"EquityMonitor: Max drawdown exceeded! Current DD from peak: {dd_pct:.2f}%, Session PnL: {pnl_pct:.2f}%")
            return {
                "halt_trading": True,
                "reason": f"Daily drawdown > {self.max_drawdown_limit}%",
                "size_multiplier": 0.0
            }

        # 2. Check Consecutive Losses
        streak = 0
        if self.memory:
            streak = self.memory.get_consecutive_losses()

        size_multiplier = 1.0
        
        if streak >= self.loss_streak_threshold:
            # Entering recovery mode (half position size for next 5 trades)
            self.recovery_trades_left = 5
            
        if self.recovery_trades_left > 0:
            size_multiplier = 0.5
            # We decrement this elsewhere when a trade is placed, 
            # or just leave it tracking here. Actually, we'll let engine decrement it,
            # or just rely on streak. If streak stays >= 3, it's always 0.5.
            # If streak breaks, we reset.
            if streak == 0:
                self.recovery_trades_left = 0
                size_multiplier = 1.0

        return {
            "halt_trading": False,
            "reason": "OK",
            "size_multiplier": size_multiplier
        }
