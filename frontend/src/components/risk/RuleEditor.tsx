import React, { useState } from 'react';

export function RuleEditor() {
  const [profile, setProfile] = useState({
    risk_rules: {
      daily_loss_limit_pct: 5.0,
      max_drawdown_pct: 10.0,
      max_risk_per_trade_pct: 0.5
    },
    trading_rules: {
      max_lot_size: 5.0,
      allowed_symbols: ["EURUSD", "GBPUSD", "XAUUSD"]
    }
  });

  return (
    <div className="bg-card border border-card-border rounded-xl p-6 shadow-sm mt-4">
      <h2 className="text-xl font-bold text-primary mb-4">Account Rule Editor</h2>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="text-xs text-muted block mb-1">Daily Loss Limit (%)</label>
          <input
            type="number"
            className="w-full bg-slate-800 border border-slate-700 p-2 rounded"
            value={profile.risk_rules.daily_loss_limit_pct}
            onChange={(e) => setProfile({...profile, risk_rules: {...profile.risk_rules, daily_loss_limit_pct: parseFloat(e.target.value)}})}
          />
        </div>
        <div>
          <label className="text-xs text-muted block mb-1">Max Total Drawdown (%)</label>
          <input
            type="number"
            className="w-full bg-slate-800 border border-slate-700 p-2 rounded"
            value={profile.risk_rules.max_drawdown_pct}
            onChange={(e) => setProfile({...profile, risk_rules: {...profile.risk_rules, max_drawdown_pct: parseFloat(e.target.value)}})}
          />
        </div>
        <div>
          <label className="text-xs text-muted block mb-1">Max Risk Per Trade (%)</label>
          <input
            type="number"
            className="w-full bg-slate-800 border border-slate-700 p-2 rounded"
            value={profile.risk_rules.max_risk_per_trade_pct}
            onChange={(e) => setProfile({...profile, risk_rules: {...profile.risk_rules, max_risk_per_trade_pct: parseFloat(e.target.value)}})}
          />
        </div>
        <div>
          <label className="text-xs text-muted block mb-1">Max Lot Size</label>
          <input
            type="number"
            className="w-full bg-slate-800 border border-slate-700 p-2 rounded"
            value={profile.trading_rules.max_lot_size}
            onChange={(e) => setProfile({...profile, trading_rules: {...profile.trading_rules, max_lot_size: parseFloat(e.target.value)}})}
          />
        </div>
      </div>
      <button className="mt-4 bg-primary text-primary-foreground px-4 py-2 rounded font-bold w-full hover:bg-primary/90 transition-colors">
        Save Profile Rules
      </button>
    </div>
  );
}
