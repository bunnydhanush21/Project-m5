import logging

log = logging.getLogger("PositionSizer")

class PositionSizer:
    """
    Dynamic Position Sizing based on the Kelly Criterion.
    """
    def __init__(self, trade_analyzer=None):
        self.analyzer = trade_analyzer
        self.max_kelly_fraction = 0.25  # Quarter Kelly for safety
        self.max_lots_per_trade = 2.0
        self.min_lots = 0.01
        self.max_drawdown_limit = 0.15  # 15% max drawdown before pausing

    def calculate_lot_size(self, balance: float, sl_pips: float, pip_value: float = 10.0, fallback_risk_pct: float = 0.01, peak_balance: float = None, profile_rules: dict = None) -> float:
        """
        Calculate lot size using Kelly Criterion based on recent performance.
        Adapts dynamically to the Multi-Account Rule Engine (e.g. FundingPips limit vs Personal limit).
        """
        if sl_pips <= 0:
            return self.min_lots

        # Default to fallback risk
        risk_pct = fallback_risk_pct

        # Override with dynamic Multi-Account Profile rules if present
        if profile_rules:
            if "max_risk_per_trade_pct" in profile_rules.get("risk_rules", {}):
                fallback_risk_pct = profile_rules["risk_rules"]["max_risk_per_trade_pct"] / 100.0
            if "max_lot_size" in profile_rules.get("trading_rules", {}):
                self.max_lots_per_trade = profile_rules["trading_rules"]["max_lot_size"]
            if "max_drawdown_pct" in profile_rules.get("risk_rules", {}):
                self.max_drawdown_limit = profile_rules["risk_rules"]["max_drawdown_pct"] / 100.0

        if self.analyzer:
            metrics = self.analyzer.compute_session_metrics()
            win_rate = metrics.get("win_rate", 0) / 100.0
            avg_win = metrics.get("avg_win", 0)
            avg_loss = metrics.get("avg_loss", 0)

            if win_rate > 0 and avg_win > 0 and avg_loss > 0:
                # Kelly Formula: W - ((1 - W) / R)
                # W = Win Probability, R = Win/Loss Ratio
                w_l_ratio = avg_win / avg_loss
                kelly_pct = win_rate - ((1.0 - win_rate) / w_l_ratio)
                
                # Use a fraction of Kelly for risk management
                adj_kelly = kelly_pct * self.max_kelly_fraction
                
                if adj_kelly > 0:
                    # Cap risk per trade at max 5% even if Kelly says higher
                    risk_pct = min(adj_kelly, 0.05)
                    log.debug(f"Kelly Sizing: WR={win_rate:.2f}, W/L={w_l_ratio:.2f} -> Risk Pct={risk_pct*100:.2f}%")
                else:
                    # Negative expected value -> minimum risk
                    risk_pct = 0.001
                    log.debug(f"Kelly Sizing: Negative EV (Kelly={kelly_pct:.4f}). Minimizing risk.")

        # Drawdown Protection / Risk of Ruin
        if peak_balance and peak_balance > balance:
            drawdown_pct = (peak_balance - balance) / peak_balance
            if drawdown_pct >= self.max_drawdown_limit:
                log.warning(f"CRITICAL DRAWDOWN ({drawdown_pct*100:.1f}%). Halting active risk.")
                risk_pct = 0.0  # Pause trading
            elif drawdown_pct > 0.05:
                # Taper risk linearly as drawdown increases from 5% to 15%
                penalty = (drawdown_pct - 0.05) / (self.max_drawdown_limit - 0.05)
                risk_pct = risk_pct * (1.0 - penalty)
                log.info(f"Drawdown Protection Active ({drawdown_pct*100:.1f}%). Reduced risk to {risk_pct*100:.2f}%")

        if risk_pct <= 0.0:
            return 0.0

        risk_usd = balance * risk_pct
        raw_lot = risk_usd / (sl_pips * pip_value)
        
        # Apply strict limits
        lot = max(self.min_lots, min(round(raw_lot, 2), self.max_lots_per_trade))
        return lot
