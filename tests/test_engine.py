import pytest
import asyncio
from core.engine import EventEngine
from trading.paper_exchange import PaperExchange
from ai.atlas_agent import ATLASStrategy
from risk.fundingpips_protection import FundingPipsProtection

@pytest.mark.asyncio
async def test_engine_init():
    exchange = PaperExchange()
    atlas = ATLASStrategy(provider="mlx", model="mlx-community/Llama-3-8B-Instruct-4bit")
    # Instead of real args, use a dummy
    class DummyArgs:
        assets = ["EURUSD"]
        interval = "5m"
    engine = EventEngine(exchange, atlas, None, None, DummyArgs())
    assert hasattr(engine, 'run')
    assert engine.exchange is not None
