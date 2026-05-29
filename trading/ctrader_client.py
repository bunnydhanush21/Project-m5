import os
import asyncio
import logging
from typing import Optional, Dict, List
from datetime import datetime
from trading.exchange_api import BravoExchange

try:
    from ctrader_open_api import Client, Protobuf, TcpProtocol
    from ctrader_open_api.endpoints import Endpoints
    from ctrader_open_api.messages.OpenApiCommonMessages_pb2 import *
    from ctrader_open_api.messages.OpenApiMessages_pb2 import *
    from twisted.internet import reactor
    import threading
    CTRADER_AVAILABLE = True
except ImportError:
    CTRADER_AVAILABLE = False

logger = logging.getLogger("CTraderClient")

class CTraderExchange(BravoExchange):
    """
    Direct cTrader connection via cTrader Open API (Protobuf over TCP).
    """
    def __init__(self):
        # Do not call super().__init__() to avoid Web3 dummy key crash
        self.app_id = os.getenv("CTRADER_APP_ID")
        self.app_secret = os.getenv("CTRADER_APP_SECRET")
        self.account_id = os.getenv("CTRADER_ACCOUNT_ID")
        self.token = os.getenv("CTRADER_TOKEN")
        self.client = None
        self.connected = False
        self.balance = 0.0
        self.equity = 0.0

    def connect(self) -> dict:
        if not CTRADER_AVAILABLE:
            return {"status": "error", "message": "ctrader-open-api package not installed."}
        
        if not self.app_id or not self.token:
            logger.error("cTrader App ID or Token missing from configuration.")
            return {"status": "error", "message": "Missing credentials"}

        # We need to run Twisted reactor in a separate thread if not already running
        if not reactor.running:
            threading.Thread(target=reactor.run, args=(False,), daemon=True).start()

        self.client = Client(Endpoints.PROTO_O_A_API_HOST, Endpoints.PROTO_O_A_API_PORT, TcpProtocol)
        self.client.setConnectedCallback(self._connected_cb)
        self.client.setDisconnectedCallback(self._disconnected_cb)
        self.client.setMessageReceivedCallback(self._message_received_cb)
        
        # Start connection process
        self.client.startService()

        return {
            "status": "connecting",
            "message": "cTrader Open API connection initiated.",
            "account_name": f"cTrader ({self.account_id})",
            "balance": 0.0,
            "equity": 0.0,
            "currency": "USD"
        }

    def _connected_cb(self):
        logger.info("cTrader TCP Connected. Sending App Auth...")
        # Authenticate App
        request = ProtoOAApplicationAuthReq()
        request.clientId = self.app_id
        request.clientSecret = self.app_secret
        self.client.send(request)

    def _disconnected_cb(self, reason):
        logger.warning(f"cTrader Disconnected: {reason}")
        self.connected = False

    def _message_received_cb(self, message):
        # Handle incoming protobuf messages
        if message.payloadType == PROTO_OA_APPLICATION_AUTH_RES:
            logger.info("cTrader App Authenticated. Sending Account Auth...")
            req = ProtoOAAccountAuthReq()
            req.ctidTraderAccountId = int(self.account_id)
            req.accessToken = self.token
            self.client.send(req)
        
        elif message.payloadType == PROTO_OA_ACCOUNT_AUTH_RES:
            self.connected = True
            logger.info("✅ cTrader Account Authenticated!")
            # Request trader data to get balance
            req = ProtoOATraderReq()
            req.ctidTraderAccountId = int(self.account_id)
            self.client.send(req)

        elif message.payloadType == PROTO_OA_TRADER_RES:
            trader = Protobuf.extract(message)
            self.balance = trader.trader.balance / 100.0
            self.equity = trader.trader.equity / 100.0
            logger.info(f"cTrader Balance: {self.balance}, Equity: {self.equity}")
            
        elif message.payloadType == PROTO_OA_EXECUTION_EVENT:
            event = Protobuf.extract(message)
            logger.info(f"cTrader Execution Event: {event.executionType}")

    async def get_current_price(self, symbol: str) -> Optional[float]:
        # Implement symbol translation and spot request. 
        # For MVP, return dummy or cached price.
        if not self.connected:
            return None
        return 1.0 # Placeholder for direct tick requests

    async def place_buy_order(self, symbol: str, amount: float, sl: float = None, tp: float = None) -> dict:
        if not self.connected:
            return {"status": "error", "message": "Not connected"}
        req = ProtoOANewOrderReq()
        req.ctidTraderAccountId = int(self.account_id)
        req.symbolId = 1 # Would need symbol mapping
        req.orderType = MARKET
        req.tradeSide = BUY
        req.volume = int(amount * 100000) # Volume in units
        if sl: req.stopLoss = sl
        if tp: req.takeProfit = tp
        self.client.send(req)
        return {"status": "ok", "message": "Buy Order Sent"}

    async def place_sell_order(self, symbol: str, amount: float, sl: float = None, tp: float = None) -> dict:
        if not self.connected:
            return {"status": "error", "message": "Not connected"}
        req = ProtoOANewOrderReq()
        req.ctidTraderAccountId = int(self.account_id)
        req.symbolId = 1 
        req.orderType = MARKET
        req.tradeSide = SELL
        req.volume = int(amount * 100000) 
        if sl: req.stopLoss = sl
        if tp: req.takeProfit = tp
        self.client.send(req)
        return {"status": "ok", "message": "Sell Order Sent"}

    def close_position(self, ticket: str) -> dict:
        if not self.connected:
            return {"status": "error", "message": "Not connected"}
        req = ProtoOAClosePositionReq()
        req.ctidTraderAccountId = int(self.account_id)
        req.positionId = int(ticket)
        req.volume = 0 # 0 means close full volume
        self.client.send(req)
        return {"status": "ok", "message": f"Close request sent for {ticket}"}
