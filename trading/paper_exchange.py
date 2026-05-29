import logging
import asyncio
from typing import Optional, Dict
from trading.exchange_api import BravoExchange
import uuid

logger = logging.getLogger("PaperExchange")

class PaperExchange(BravoExchange):
    """
    Virtual Exchange Adapter for Paper Trading / Simulation Mode.
    Executes trades internally without risking live capital, assuming perfect fills based on current market data.
    """
    def __init__(self, initial_balance=10000.0):
        # Do not call super().__init__() because BravoExchange tries to load
        # Web3 and parse a live private_key which might fail if using dummy .env values.
        self.balance = initial_balance
        self.positions: Dict[str, dict] = {}
        self.trade_history = []
        logger.info(f"PaperExchange initialized with virtual balance: ${self.balance:.2f}")

    def connect(self):
        logger.info("Connected to Paper Trading Environment (Simulation Mode).")
        return {"account_number": "PAPER-001", "balance": self.balance, "currency": "USD"}

    async def get_current_price(self, symbol: str) -> Optional[float]:
        # Delegate to the real exchange logic (e.g. CCXT or MT5 fetcher) 
        # to get live data for paper trading
        return await super().get_current_price(symbol)

    async def get_candles(self, symbol: str, timeframe: str, limit: int = 100):
        return await super().get_candles(symbol, timeframe, limit)

    async def place_buy_order(self, symbol: str, amount: float, sl: float = None, tp: float = None) -> dict:
        price = await self.get_current_price(symbol)
        if not price:
            return {"status": "error", "message": "Price unavailable for paper execution"}
            
        ticket = str(uuid.uuid4())[:8]
        order = {
            "ticket": ticket,
            "symbol": symbol,
            "action": "BUY",
            "amount": amount,
            "entry_price": price,
            "sl": sl,
            "tp": tp,
            "status": "ok"
        }
        self.positions[ticket] = order
        logger.info(f"[PAPER] Executed BUY {symbol} {amount} @ {price:.5f} (SL: {sl}, TP: {tp})")
        return order

    async def place_sell_order(self, symbol: str, amount: float, sl: float = None, tp: float = None) -> dict:
        price = await self.get_current_price(symbol)
        if not price:
            return {"status": "error", "message": "Price unavailable for paper execution"}
            
        ticket = str(uuid.uuid4())[:8]
        order = {
            "ticket": ticket,
            "symbol": symbol,
            "action": "SELL",
            "amount": amount,
            "entry_price": price,
            "sl": sl,
            "tp": tp,
            "status": "ok"
        }
        self.positions[ticket] = order
        logger.info(f"[PAPER] Executed SELL {symbol} {amount} @ {price:.5f} (SL: {sl}, TP: {tp})")
        return order
        
    def close_position(self, ticket: str) -> dict:
        if ticket in self.positions:
            pos = self.positions.pop(ticket)
            logger.info(f"[PAPER] Closed position {ticket} for {pos['symbol']}")
            return {"status": "ok", "message": "Position closed"}
        return {"status": "error", "message": "Position not found"}
