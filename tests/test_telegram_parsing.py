import pytest
from telegram.analyzer import TelegramAnalyzer

@pytest.mark.asyncio
async def test_telegram_analyzer_init():
    # Because MLX instantiation could be heavy, we just mock or test the class structure here
    analyzer = TelegramAnalyzer()
    assert hasattr(analyzer, 'analyze_signal')
    assert analyzer.ctrader is not None
