import React from 'react';
import { Card } from '@/components/ui/Card';
import { useBackend } from '@/lib/BackendContext';

export function LivePositions() {
  const { state } = useBackend();
  const positions = state.user_state?.positions || [];

  return (
    <Card>
      <div className="font-semibold mb-4 text-primary">🔴 Live Positions</div>
      {positions.length === 0 ? (
        <div className="text-sm text-muted text-center py-6">No active positions.</div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-xs text-muted border-b border-card-border">
              <tr>
                <th className="pb-2 font-medium">Asset</th>
                <th className="pb-2 font-medium">Direction</th>
                <th className="pb-2 font-medium text-right">Size</th>
                <th className="pb-2 font-medium text-right">Entry</th>
                <th className="pb-2 font-medium text-right">Current</th>
                <th className="pb-2 font-medium text-right">PnL</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((pos: any, idx: number) => (
                <tr key={idx} className="border-b border-card-border/50 last:border-0 hover:bg-white/5 transition-colors">
                  <td className="py-3 font-semibold">{pos.symbol}</td>
                  <td className={`py-3 font-bold ${pos.direction === 'LONG' ? 'text-success' : 'text-danger'}`}>
                    {pos.direction}
                  </td>
                  <td className="py-3 text-right">{pos.volume}</td>
                  <td className="py-3 text-right font-mono">{pos.entry_price.toFixed(5)}</td>
                  <td className="py-3 text-right font-mono">{pos.current_price.toFixed(5)}</td>
                  <td className={`py-3 text-right font-bold ${pos.pnl >= 0 ? 'text-success' : 'text-danger'}`}>
                    ${pos.pnl.toFixed(2)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  );
}
