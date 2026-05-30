import React, { useEffect, useState } from 'react';
import { MetricsGrid } from './MetricsGrid';
import { TopMovers } from './TopMovers';
import { RecentTrades } from './RecentTrades';
import { LivePositions } from './LivePositions';
import { FastExecutionPanel } from '@/components/markets/FastExecutionPanel';
import TelegramFeed from '@/components/telegram/TelegramFeed';
import RiskMonitor from '@/components/risk/RiskMonitor';
import { SystemHealth } from './SystemHealth';
import { RuleEditor } from '@/components/risk/RuleEditor';
import { AccountManager } from './AccountManager';
import { Card } from '@/components/ui/Card';
import { useBackend } from '@/lib/BackendContext';

const ALL_MARKETS = [
  'EUR/USD', 'GBP/USD', 'USD/JPY', 'AUD/USD', 'USD/CAD', 'GBP/JPY',
  'XAU/USD', 'XAG/USD', 'WTI/USD',
  'BTC/USD', 'ETH/USD', 'SOL/USD'
];

export function DashboardModule() {
  const [mounted, setMounted] = useState(false);
  const [currentDate, setCurrentDate] = useState('');
  const { state } = useBackend();

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setMounted(true);
    setCurrentDate(new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' }));
  }, []);

  if (!mounted) return null; // Avoid hydration mismatch completely

  const ai = state.ai_intelligence || {};

  return (
    <div className="flex flex-col gap-4 animate-in fade-in duration-300">
      <div className="flex justify-between items-end">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Trading Dashboard</h1>
          <p className="text-xs text-muted mt-1">
            {currentDate}
          </p>
        </div>
      </div>

      <MetricsGrid />

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="glass-panel rounded-xl p-3 flex flex-col justify-center">
          <div className="text-[10px] text-muted font-bold tracking-wider mb-1">EQUITY MONITOR</div>
          <div className={`text-sm font-bold ${ai.equity_status === 'HALTED' ? 'text-danger' : ai.equity_status === 'RECOVERING' ? 'text-warning' : 'text-success'}`}>
            {ai.equity_status || 'OK'}
          </div>
        </div>
        <div className="glass-panel rounded-xl p-3 flex flex-col justify-center">
          <div className="text-[10px] text-muted font-bold tracking-wider mb-1">MODEL DRIFT</div>
          <div className={`text-sm font-bold ${ai.model_drift === 'DETECTED' ? 'text-warning' : 'text-success'}`}>
            {ai.model_drift || 'OK'}
          </div>
        </div>
        <div className="glass-panel rounded-xl p-3 col-span-2 flex flex-col justify-center">
          <div className="text-[10px] text-muted font-bold tracking-wider mb-1">CURRENT MARKET REGIME (AI INFERENCE)</div>
          <div className="text-sm font-bold text-cyan-400">
            {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
            {ai.regimes ? Object.entries(ai.regimes).map(([pair, data]: any) => `${pair}: ${data.regime}`).join(' | ') : 'Analyzing...'}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4">
        <div className="xl:col-span-2 flex flex-col gap-4">
          <AccountManager />
          <LivePositions />
          <RiskMonitor />
          <FastExecutionPanel />
          <RuleEditor />
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <TopMovers />
            <RecentTrades />
          </div>
        </div>
        <div className="xl:col-span-1 flex flex-col gap-4">
          <TelegramFeed />
          <SystemHealth />
        </div>
      </div>

      <Card>
        <div className="font-semibold mb-4 text-primary">📡 Market Scanner & Overview</div>
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-2">
          {ALL_MARKETS.map((a, i) => {
            // Deterministic mock values instead of Math.random()
            const isCrypto = a.includes('BTC') || a.includes('ETH') || a.includes('SOL');
            const price = isCrypto ? (50000 + (i * 1234.56)).toFixed(2) : (1.0 + (i * 0.05)).toFixed(5);
            const change = ((i % 2 === 0 ? 1 : -1) * (i * 0.45 + 0.1)).toFixed(2);
            const isUp = parseFloat(change) >= 0;

            return (
              <div key={a} className="glass-panel rounded-lg p-3 text-center transition-transform hover:scale-105">
                <div className="text-[10px] text-muted mb-1 font-medium">{a}</div>
                <div className="font-bold text-sm font-mono">{price}</div>
                <div className={`text-[11px] mt-1 font-semibold ${isUp ? 'text-success' : 'text-danger'}`}>
                  {isUp ? '+' : ''}{change}%
                </div>
              </div>
            );
          })}
        </div>
      </Card>
    </div>
  );
}
