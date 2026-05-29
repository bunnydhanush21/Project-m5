"use client";

import React, { useEffect, useState } from "react";
import { MessageSquare, ShieldAlert, CheckCircle, Clock } from "lucide-react";

interface TelegramSignal {
  id: number;
  asset: string;
  action: string;
  entry_price: number;
  sl: number;
  tp: number;
  confidence_score: number;
  ranking_score: number;
  status: string;
  is_duplicate: boolean;
  is_spam: boolean;
  timestamp: string;
  original_message: string;
}

export default function TelegramFeed() {
  const [signals, setSignals] = useState<TelegramSignal[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    // In a real app, this would be a WebSocket or API call
    // Simulating initial load for the mock UI
    const mockSignals = [
      {
        id: 1,
        asset: "XAUUSD",
        action: "BUY",
        entry_price: 2345.5,
        sl: 2340.0,
        tp: 2355.0,
        confidence_score: 85,
        ranking_score: 92,
        status: "QUEUED_FOR_EXECUTION",
        is_duplicate: false,
        is_spam: false,
        timestamp: new Date().toISOString(),
        original_message: "Buy Gold at 2345.5, SL 2340, TP 2355"
      },
      {
        id: 2,
        asset: "BTCUSD",
        action: "SELL",
        entry_price: 64000,
        sl: 65000,
        tp: 62000,
        confidence_score: 45,
        ranking_score: 30,
        status: "DUPLICATE",
        is_duplicate: true,
        is_spam: false,
        timestamp: new Date(Date.now() - 3600000).toISOString(),
        original_message: "Short BTC from 64k!"
      }
    ];
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setSignals(mockSignals);
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setLoading(false);
  }, []);

  if (loading) {
    return <div className="animate-pulse bg-gray-800/50 rounded-xl h-96 w-full" />;
  }

  return (
    <div className="bg-gray-900/40 backdrop-blur-md border border-gray-800/50 rounded-xl p-4 md:p-6 w-full shadow-2xl transition-all duration-300 hover:border-blue-500/30">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-2">
          <MessageSquare className="w-5 h-5 text-blue-400" />
          <h2 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent">
            Intelligence Feed
          </h2>
        </div>
        <span className="text-xs font-medium px-2 py-1 bg-green-500/20 text-green-400 rounded-full flex items-center gap-1">
          <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
          Live Listening
        </span>
      </div>

      <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2 custom-scrollbar">
        {signals.map((sig) => (
          <div 
            key={sig.id} 
            className={`p-4 rounded-lg border transition-all duration-200 hover:-translate-y-1 ${
              sig.is_spam 
                ? 'bg-red-900/20 border-red-800/30' 
                : sig.is_duplicate 
                  ? 'bg-gray-800/30 border-gray-700/50 opacity-60'
                  : 'bg-indigo-900/20 border-indigo-500/30 hover:border-indigo-400/50 hover:shadow-[0_0_15px_rgba(99,102,241,0.1)]'
            }`}
          >
            <div className="flex justify-between items-start mb-2">
              <div className="flex items-center gap-2">
                <span className={`px-2 py-0.5 text-xs font-bold rounded ${sig.action === 'BUY' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                  {sig.action}
                </span>
                <span className="font-bold text-gray-200">{sig.asset}</span>
              </div>
              <div className="flex items-center gap-1 text-xs text-gray-500">
                <Clock className="w-3 h-3" />
                {new Date(sig.timestamp).toLocaleTimeString()}
              </div>
            </div>

            <div className="grid grid-cols-3 gap-2 mb-3 text-sm">
              <div className="bg-gray-950/50 p-2 rounded border border-gray-800/50">
                <span className="text-gray-500 text-xs block">ENTRY</span>
                <span className="font-mono text-gray-300">{sig.entry_price || 'Market'}</span>
              </div>
              <div className="bg-gray-950/50 p-2 rounded border border-gray-800/50">
                <span className="text-gray-500 text-xs block">SL</span>
                <span className="font-mono text-red-400/80">{sig.sl || '-'}</span>
              </div>
              <div className="bg-gray-950/50 p-2 rounded border border-gray-800/50">
                <span className="text-gray-500 text-xs block">TP</span>
                <span className="font-mono text-green-400/80">{sig.tp || '-'}</span>
              </div>
            </div>

            <div className="text-sm text-gray-400 line-clamp-2 italic border-l-2 border-gray-700 pl-2 mb-3">
              &quot;{sig.original_message}&quot;
            </div>

            <div className="flex items-center justify-between mt-2 pt-3 border-t border-gray-800/50">
              <div className="flex gap-3 text-xs">
                <span className="text-gray-400">
                  AI Rank: <strong className={sig.ranking_score > 75 ? 'text-green-400' : 'text-yellow-400'}>{sig.ranking_score}/100</strong>
                </span>
              </div>
              <div>
                {sig.status === 'QUEUED_FOR_EXECUTION' && (
                  <span className="flex items-center gap-1 text-xs text-blue-400">
                    <CheckCircle className="w-3 h-3" /> Executing
                  </span>
                )}
                {sig.is_duplicate && (
                  <span className="flex items-center gap-1 text-xs text-orange-400">
                    <ShieldAlert className="w-3 h-3" /> Ignored Duplicate
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
