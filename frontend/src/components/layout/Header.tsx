'use client';

import React, { useEffect, useState } from 'react';
import { useBackend } from '@/lib/BackendContext';
import { cn } from '@/components/ui/Card';

export function Header() {
  const [mounted, setMounted] = useState(false);
  const [time, setTime] = useState('');
  
  const { isConnected, state, controlAgent } = useBackend();
  const [isToggling, setIsToggling] = useState(false);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setMounted(true);
    setTime(new Date().toLocaleTimeString());
    const int = setInterval(() => {
      setTime(new Date().toLocaleTimeString());
    }, 1000);
    return () => clearInterval(int);
  }, []);

  if (!mounted) return null;

  const handleToggleAgent = async () => {
    setIsToggling(true);
    await controlAgent(state.agent_running ? 'STOP' : 'START');
    setIsToggling(false);
  };

  return (
    <div className="bg-[#181a20] border-b border-[#2a2c36] p-3 px-5 flex items-center justify-between sticky top-0 z-50">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center">
          <img src="https://perala.in/logo.png" alt="Perala Logo" className="w-6 h-6 object-contain" onError={(e) => { e.currentTarget.style.display = 'none'; }} />
        </div>
        <div>
          <div className="font-bold text-base tracking-tight leading-tight text-white">AI Bravo (Perala Theme)</div>
          <div className="text-[11px] text-muted font-medium">cTrader Autonomous Agent</div>
        </div>
      </div>
      
      <div className="flex items-center gap-4">
        {state.user_state.balance > 0 && (
          <div className="hidden md:flex items-center gap-4 mr-4 bg-[#0f1117] px-3 py-1.5 rounded-full border border-[#2a2c36]">
            <span className="text-[11px] text-muted font-semibold tracking-wide">BALANCE:</span>
            <span className="font-bold font-mono text-sm text-white">${state.user_state.balance.toLocaleString()}</span>
            <span className="text-[11px] text-muted font-semibold tracking-wide ml-2">EQUITY:</span>
            <span className="font-bold font-mono text-sm text-primary">${state.user_state.total_value.toLocaleString()}</span>
          </div>
        )}
        <button 
          onClick={handleToggleAgent}
          disabled={!isConnected || isToggling}
          className={cn(
            "px-4 py-1.5 rounded-full text-xs font-bold transition-all flex items-center gap-2",
            state.agent_running 
              ? "bg-danger/20 text-danger border border-danger hover:bg-danger/30" 
              : "bg-success/20 text-success border border-success hover:bg-success/30",
            (!isConnected || isToggling) && "opacity-50 cursor-not-allowed"
          )}
        >
          <span className={cn("w-2 h-2 rounded-full", state.agent_running ? "bg-danger animate-pulse" : "bg-success")}></span>
          {isToggling ? '...' : state.agent_running ? 'STOP AGENT' : 'START AGENT'}
        </button>

        <div className="flex items-center gap-2 bg-[#0f1117] px-3 py-1.5 rounded-full border border-[#2a2c36]">
          <span className={cn(
            "inline-block w-2 h-2 rounded-full",
            isConnected ? "bg-success animate-pulse shadow-[0_0_8px_#10b981]" : "bg-danger"
          )}></span>
          <span className={cn("text-[10px] font-bold", isConnected ? "text-success" : "text-danger")}>
            {isConnected ? 'WS CONNECTED' : 'WS DISCONNECTED'}
          </span>
        </div>
        
        <span className="text-[11px] text-muted font-mono font-medium ml-2 w-20 text-right">{time}</span>
      </div>
    </div>
  );
}
