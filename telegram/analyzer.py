import sqlite3
import time
import logging
from telegram.db import TelegramDB
from ai.atlas_agent import ATLASStrategy
from trading.ctrader_client import CTraderExchange
import asyncio

log = logging.getLogger("TeleAnalyzer")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [Analyzer] %(message)s")

class TelegramAnalyzer:
    def __init__(self):
        self.db = TelegramDB()
        self.atlas = ATLASStrategy(provider="mlx", model="mlx-community/Llama-3-8B-Instruct-4bit")
        self.ctrader = CTraderExchange()
        self.ctrader.connect()

    def get_pending_signals(self, limit=10):
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.*, m.content as raw_content 
                FROM signals s
                JOIN messages m ON s.message_id = m.message_id AND s.chat_id = m.chat_id
                WHERE s.ai_rating = 'PENDING_ANALYSIS' AND s.status != 'NOT_A_SIGNAL'
                LIMIT ?
            ''', (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def update_signal_rating(self, signal_id: int, confidence: float, ai_rating: str, status: str):
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE signals 
                SET confidence_score = ?, ai_rating = ?, status = ?
                WHERE id = ?
            ''', (confidence, ai_rating, status, signal_id))
            conn.commit()

    def _is_spam(self, content: str) -> bool:
        """Heuristic spam filter to drop obvious junk before MLX overhead."""
        spam_keywords = ["vip", "join now", "link in bio", "100% win rate", "guaranteed", "promo", "discount"]
        content_lower = content.lower()
        return any(kw in content_lower for kw in spam_keywords)

    async def analyze_signal(self, signal: dict):
        raw_content = signal.get('raw_content', '')
        if self._is_spam(raw_content):
            log.warning(f"Signal {signal['id']} flagged as SPAM. Dropping.")
            return {"confidence": 0, "reasoning": "Detected as promotional spam.", "recommendation": "REJECT"}

        asset = signal.get("asset", "UNKNOWN")
        action = signal.get("action", "UNKNOWN")
        sl = signal.get("sl")
        tp = signal.get("tp")
        signal_type = signal.get("signal_type", "ENTRY")
        tp2 = signal.get("tp2")
        tp3 = signal.get("tp3")
        
        # 1. Fetch live market context
        price = await self.ctrader.get_current_price(asset)
        
        prompt = f"""
You are an expert quantitative analyst filtering Telegram signals.
Signal Type: {signal_type}
Asset: {asset}
Action: {action}
Reported SL: {sl}
Reported TP1: {tp}
Reported TP2: {tp2}
Reported TP3: {tp3}
Ticket Modification Target: {signal.get('ticket')}

Original message: "{raw_content}"

Current Live Market Price for {asset}: {price if price else 'UNKNOWN'}

Evaluate this setup from an institutional perspective.
If ENTRY: Calculate Risk-to-Reward. Is the SL too tight? Are the multiple TPs realistic? Does it match current market flow?
If MODIFY_SL: Is moving the stop loss to this level safe or does it risk getting prematurely stopped out?
If CLOSE_PARTIAL: Should we take profits here based on current price action?

Provide a strict analysis and a confidence score (0 to 100).

Return ONLY JSON format:
{{
    "confidence": float (0-100),
    "reasoning": "brief bearish/bullish case and risk assessment",
    "recommendation": "APPROVE" or "REJECT"
}}
"""
        try:
            # Use local MLX LLM for zero-latency Apple Silicon inference
            # Offload to thread to prevent blocking asyncio event loop
            import json
            import asyncio
            loop = asyncio.get_running_loop()
            response_text = await loop.run_in_executor(None, self.atlas._call_mlx, prompt)
            data = json.loads(response_text)
            return data
        except Exception as e:
            log.error(f"Failed to analyze signal {signal['id']}: {e}")
            return None

    async def run_cycle(self):
        signals = self.get_pending_signals()
        if not signals:
            return
            
        log.info(f"Analyzing {len(signals)} pending signals...")
        for sig in signals:
            analysis = await self.analyze_signal(sig)
            if analysis:
                status = "APPROVED" if analysis.get("recommendation") == "APPROVE" else "REJECTED"
                self.update_signal_rating(
                    sig["id"], 
                    analysis.get("confidence", 0), 
                    analysis.get("reasoning", "Analysis failed"),
                    status
                )
                log.info(f"Analyzed Signal {sig['id']}: {status} (Conf: {analysis.get('confidence')})")
            else:
                self.update_signal_rating(sig["id"], 0, "AI Error during evaluation", "ERROR")

    async def start_loop(self, interval=30):
        log.info("Starting Telegram Signal Analyzer...")
        while True:
            await self.run_cycle()
            import asyncio
            await asyncio.sleep(interval)

if __name__ == "__main__":
    import asyncio
    analyzer = TelegramAnalyzer()
    asyncio.run(analyzer.start_loop())
