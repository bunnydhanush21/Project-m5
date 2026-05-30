import pytest
import asyncio
from trading.ctrader_client import CTraderExchange

@pytest.mark.asyncio
async def test_ctrader_client_init():
    exchange = CTraderExchange()
    assert exchange.connected is False
    assert exchange.balance == 0.0
