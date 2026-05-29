import React from 'react';
import { Card } from '@/components/ui/Card';
import { useBackend } from '@/lib/BackendContext';

export function SystemHealth() {
  const { state } = useBackend();
  const heartbeat = state.heartbeat || {};
  const status = heartbeat.status || 'OFFLINE';

  return (
    <Card>
      <div className="flex justify-between items-center mb-4">
        <div className="font-semibold text-primary">🩺 System Health</div>
        <div className={`px-2 py-1 text-[10px] font-bold rounded-full ${status === 'OK' ? 'bg-success/20 text-success' : 'bg-danger/20 text-danger'}`}>
          {status}
        </div>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div>
          <div className="text-[10px] text-muted uppercase">Last AI Audit</div>
          <div className="text-sm font-mono mt-1">{heartbeat.last_check || 'N/A'}</div>
        </div>
        <div>
          <div className="text-[10px] text-muted uppercase">Safe Mode</div>
          <div className={`text-sm font-bold mt-1 ${heartbeat.safe_mode_active ? 'text-danger' : 'text-success'}`}>
            {heartbeat.safe_mode_active ? 'ENGAGED' : 'OFF'}
          </div>
        </div>
        <div className="col-span-2 mt-2">
          <div className="text-[10px] text-muted uppercase mb-1">Latest Diagnostic Info</div>
          <div className="text-xs bg-black/30 p-2 rounded text-slate-300 font-mono">
            {heartbeat.info || 'No diagnostic data available.'}
          </div>
        </div>
      </div>
    </Card>
  );
}
