import logging

logger = logging.getLogger("BravoExchange")

class BravoExchange:
    """
    Base class for all exchanges.
    """
    def __init__(self):
        pass

    def connect(self) -> dict:
        return {"status": "ok"}

    def disconnect(self):
        pass

    async def get_current_price(self, symbol: str):
        return None

    async def place_buy_order(self, symbol: str, amount: float, sl: float = None, tp: float = None) -> dict:
        return {"status": "error", "message": "Not implemented"}

    async def place_sell_order(self, symbol: str, amount: float, sl: float = None, tp: float = None) -> dict:
        return {"status": "error", "message": "Not implemented"}

    def close_position(self, ticket: str) -> dict:
        return {"status": "error", "message": "Not implemented"}
