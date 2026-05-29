"use client";

import React, { useEffect, useState } from "react";
import { Activity, Shield, AlertTriangle, TrendingDown } from "lucide-react";

interface RiskState {
  currentDrawdownPct: number;
  maxDrawdownLimit: number;
  activeRiskPct: number;
  openPositionsCount: number;
  status: "NORMAL" | "WARNING" | "CRITICAL";
  isProtected: boolean;
}

export default function RiskMonitor() {
  const [risk, setRisk] = useState<RiskState | null>(null);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    // Mock risk state
    setRisk({
      currentDrawdownPct: 3.2,
      maxDrawdownLimit: 15.0,
      activeRiskPct: 2.1,
      openPositionsCount: 4,
      status: "NORMAL",
      isProtected: true
    });
  }, []);

  if (!risk) return null;

  return (
    <div className="bg-gray-900/40 backdrop-blur-md border border-gray-800/50 rounded-xl p-4 md:p-6 w-full shadow-2xl transition-all duration-300 hover:border-red-500/30">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-2">
          <Shield className={`w-5 h-5 ${risk.status === 'NORMAL' ? 'text-green-400' : 'text-red-400'}`} />
          <h2 className="text-xl font-bold bg-gradient-to-r from-gray-200 to-gray-400 bg-clip-text text-transparent">
            Risk Monitor
          </h2>
        </div>
        <span className={`text-xs font-bold px-2 py-1 rounded-full ${
          risk.status === 'NORMAL' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
        }`}>
          {risk.status}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="bg-gray-950/50 p-4 rounded-lg border border-gray-800/50 flex flex-col gap-1">
          <span className="text-sm text-gray-500 flex items-center gap-1">
            <TrendingDown className="w-4 h-4" /> Drawdown
          </span>
          <div className="flex items-end gap-2">
            <span className="text-2xl font-bold font-mono text-gray-200">{risk.currentDrawdownPct}%</span>
            <span className="text-xs text-gray-500 mb-1">/ {risk.maxDrawdownLimit}%</span>
          </div>
          <div className="w-full bg-gray-800 rounded-full h-1.5 mt-2 overflow-hidden">
            <div 
              className={`h-full rounded-full ${risk.currentDrawdownPct > 10 ? 'bg-red-500' : 'bg-green-500'}`} 
              style={{ width: `${Math.min(100, (risk.currentDrawdownPct / risk.maxDrawdownLimit) * 100)}%` }}
            />
          </div>
        </div>

        <div className="bg-gray-950/50 p-4 rounded-lg border border-gray-800/50 flex flex-col gap-1">
          <span className="text-sm text-gray-500 flex items-center gap-1">
            <Activity className="w-4 h-4" /> Active Risk
          </span>
          <span className="text-2xl font-bold font-mono text-gray-200">{risk.activeRiskPct}%</span>
          <span className="text-xs text-gray-500 mt-1">Across {risk.openPositionsCount} positions</span>
        </div>
      </div>

      <div className="p-3 bg-indigo-950/30 rounded-lg border border-indigo-900/50 flex items-start gap-3">
        <AlertTriangle className="w-5 h-5 text-indigo-400 flex-shrink-0 mt-0.5" />
        <div className="text-sm text-indigo-200/80">
          <strong className="text-indigo-300 block mb-1">Dynamic Protection Active</strong>
          The Position Sizer is actively managing risk using Kelly fractional sizing. It will auto-taper exposure if drawdown exceeds 5%.
        </div>
      </div>
    </div>
  );
}
