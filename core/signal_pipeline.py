import logging
import asyncio
from typing import Dict, List, Optional
from dataclasses import dataclass
from core.rust_bridge import get_execution_pipeline

logger = logging.getLogger("SignalPipeline")

@dataclass
class TradeSignal:
    source: str
    asset: str
    action: str
    price: float
    sl_price: float
    tp_price: float
    confidence: float
    timestamp: float

class SignalProcessingPipeline:
    """
    Multi-Strategy Signal Processing Pipeline.
    Receives signals from various sources (ATLAS, Telegram, Evolver, News),
    deduplicates them, ranks them, and submits them to the Rust Execution Pipeline.
    """
    def __init__(self, risk_manager=None):
        self.risk_mgr = risk_manager
        self.active_signals: Dict[str, TradeSignal] = {}
        self.rust_queue = get_execution_pipeline(1024)
        logger.info("SignalProcessingPipeline initialized with Rust Execution Queue.")

    def submit_signal(self, signal: TradeSignal):
        """Process incoming signal from any strategy/source."""
        # Deduplication based on asset and direction
        key = f"{signal.asset}_{signal.action}"
        if key in self.active_signals:
            existing = self.active_signals[key]
            # Time-based dedup (ignore if same signal in last 5 mins)
            if signal.timestamp - existing.timestamp < 300:
                logger.debug(f"SignalPipeline: Ignoring duplicate {key} from {signal.source}")
                return
                
        self.active_signals[key] = signal
        logger.info(f"SignalPipeline: Accepted {key} from {signal.source} (Conf: {signal.confidence:.1f})")
        
        # Route to execution
        self._route_to_execution(signal)

    def _route_to_execution(self, signal: TradeSignal):
        """Submit the signal to the priority-based Rust queue."""
        if not self.rust_queue:
            logger.warning("Rust ExecutionPipeline unavailable. Dropping signal.")
            return

        priority = 1 # Normal ENTRY
        # High confidence signals get priority 2
        if signal.confidence > 80:
            priority = 2
            
        # Format payload for the Rust queue
        payload = {
            "asset": signal.asset,
            "action": signal.action,
            "price": signal.price,
            "sl": signal.sl_price,
            "tp": signal.tp_price,
            "source": signal.source
        }
        
        # Crossbeam queue submission (0.46μs latency)
        success = self.rust_queue.submit(priority, payload)
        if success:
            logger.debug(f"SignalPipeline: Queued {signal.asset} {signal.action} [Priority: {priority}]")
        else:
            logger.error(f"SignalPipeline: Failed to queue {signal.asset} {signal.action}")

    def drain_execution_queue(self):
        """Drain the Rust queue for actual cTrader execution."""
        if not self.rust_queue:
            return []
        return self.rust_queue.drain()
