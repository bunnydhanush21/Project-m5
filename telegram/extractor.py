import os
import json
import asyncio
import sqlite3
import logging
import hashlib
from datetime import datetime, timedelta
from dotenv import load_dotenv
from telegram.db import TelegramDB
from core.rust_bridge import get_signal_processor
from trading.data_feed import DirectDataFeed

load_dotenv()
log = logging.getLogger("TeleExtractor")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [Extractor] %(message)s")

PROMPT = """
You are an advanced AI trading signal extractor and spam filter.
Analyze the following Telegram message (and optional chart image).
Determine if it is a genuine trading signal, a trade modification, or just spam/chat.

Extract these exact fields in JSON:
{
    "is_signal": boolean (true if it's a valid trade setup or modify command, false if spam, chat, or news),
    "is_spam": boolean (true if it's promotional, a scam, or irrelevant),
    "signal_type": "ENTRY", "MODIFY_SL", or "CLOSE_PARTIAL" (string),
    "action": "BUY" or "SELL" (string, null if not a signal),
    "asset": "ticker symbol like XAUUSD, BTCUSD, EURUSD" (string, null if unknown),
    "entry_price": float (null if market execution or not provided),
    "sl": float (exact stop loss price, null if not provided),
    "tp": float (Take profit 1 price, null if not provided),
    "tp2": float (Take profit 2 price, null if not provided),
    "tp3": float (Take profit 3 price, null if not provided),
    "ticket": int (ticket ID if provided for modification, else null),
    "risk": float (e.g. 0.01 for 1% risk, null if not provided),
    "confidence_score": float (0.0 to 100.0, rate the clarity and detail of the setup)
}

Message:
"{message}"

Market Context (Current state for the mentioned asset, if available):
{context}
"""

class TelegramExtractor:
    def __init__(self):
        self.db = TelegramDB()
        self.data_feed = DirectDataFeed()
        self.signal_processor = get_signal_processor(lookback=5)
        self.recent_signals_cache = set()

    def get_unprocessed_messages(self, limit=50):
        with sqlite3.connect(self.db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT m.* FROM messages m
                LEFT JOIN signals s ON m.message_id = s.message_id AND m.chat_id = s.chat_id
                WHERE s.id IS NULL
                ORDER BY m.timestamp ASC
                LIMIT ?
            ''', (limit,))
            return [dict(row) for row in cursor.fetchall()]

    def _generate_fingerprint(self, parsed_data: dict) -> str:
        """Create a unique hash for a signal to detect spam duplicates across channels."""
        # A signal is a duplicate if it has the same asset, action, and entry/sl within a short timeframe
        key = f"{parsed_data.get('asset')}_{parsed_data.get('action')}_{parsed_data.get('entry_price')}_{parsed_data.get('sl')}"
        return hashlib.md5(key.encode()).hexdigest()

    async def _get_market_context(self, asset: str) -> str:
        """Fetch market context using Rust bravo_core indicators."""
        if not asset:
            return "No asset identified."
        try:
            # Fetch last 100 candles on 5m timeframe
            candles = await self.data_feed.fetch_candles(asset, "5m", 100)
            if not candles:
                return f"No recent data found for {asset}."
            
            closes = [c["c"] for c in candles]
            highs = [c["h"] for c in candles]
            lows = [c["l"] for c in candles]
            
            # Use Rust processor
            ema = self.signal_processor.compute_ema(closes, 14)
            rsi = self.signal_processor.compute_rsi(closes, 14)
            sup, res = self.signal_processor.find_support_resistance(closes)
            
            current_price = closes[-1]
            last_rsi = [r for r in rsi if r == r][-1] if any(r == r for r in rsi) else 50.0
            
            return (
                f"Current Price: {current_price}, 14-EMA: {ema[-1]:.4f}, 14-RSI: {last_rsi:.1f}, "
                f"Nearest Support: {sup:.4f}, Nearest Resistance: {res:.4f}"
            )
        except Exception as e:
            log.warning(f"Failed to fetch market context for {asset}: {e}")
            return "Market context unavailable."

    async def extract_signal(self, content: str, image_path: str = None):
        if not content and not image_path:
            return None
            
        try:
            # First pass: try to guess asset for context injection using regex
            import re
            possible_assets = re.findall(r'\b[A-Z]{3,6}\b', content)
            inferred_asset = possible_assets[0] if possible_assets else None
            
            market_context = await self._get_market_context(inferred_asset)
            
            prompt_text = PROMPT.replace("{message}", content).replace("{context}", market_context)
            
            # Local Apple Silicon Inference via MLX
            import mlx.core as mx
            from mlx_lm import load, generate
            
            # Use a fast local model for parsing
            model_name = "mlx-community/Llama-3-8B-Instruct-4bit"
            model, tokenizer = load(model_name)
            
            # Instruct format
            messages = [
                {"role": "system", "content": "You are a JSON-only signal parser."},
                {"role": "user", "content": prompt_text + "\n\nOutput ONLY valid JSON."}
            ]
            prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            
            loop = asyncio.get_running_loop()
            response_text = await loop.run_in_executor(
                None,
                lambda: generate(model, tokenizer, prompt=prompt, max_tokens=1024, verbose=False)
            )
            
            # Cleanup output
            response_text = response_text.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
                
            data = json.loads(response_text)
            return data
        except Exception as e:
            log.error(f"MLX LLM Extraction failed: {e}")
        return None

    def _calculate_ranking_score(self, extracted: dict, is_duplicate: bool) -> float:
        """Calculate a ranking score (0-100) based on confidence, completeness, and duplication."""
        if is_duplicate:
            return 10.0 # Heavily penalize duplicates
            
        base_score = extracted.get("confidence_score", 50.0)
        
        # Bonus for having precise targets
        if extracted.get("sl"): base_score += 10
        if extracted.get("tp"): base_score += 10
        if extracted.get("entry_price"): base_score += 10
        
        return min(100.0, base_score)

    async def run_cycle(self):
        messages = await asyncio.to_thread(self.get_unprocessed_messages)
        if not messages:
            return
            
        log.info(f"Processing {len(messages)} messages for signals...")
        
        for msg in messages:
            extracted = await self.extract_signal(msg["content"], msg.get("image_path"))
            
            if extracted and extracted.get("is_signal") and not extracted.get("is_spam"):
                log.info(f"Found valid signal in message {msg['message_id']}!")
                
                fingerprint = self._generate_fingerprint(extracted)
                is_duplicate = fingerprint in self.recent_signals_cache
                self.recent_signals_cache.add(fingerprint)
                
                # Prevent cache unbounded growth
                if len(self.recent_signals_cache) > 1000:
                    self.recent_signals_cache.clear()
                    
                ranking = self._calculate_ranking_score(extracted, is_duplicate)
                
                signal_data = {
                    "message_id": msg["message_id"],
                    "chat_id": msg["chat_id"],
                    "timestamp": msg["timestamp"],
                    "asset": extracted.get("asset"),
                    "action": extracted.get("action"),
                    "signal_type": extracted.get("signal_type", "ENTRY"),
                    "entry_price": extracted.get("entry_price"),
                    "sl": extracted.get("sl"),
                    "tp": extracted.get("tp"),
                    "tp2": extracted.get("tp2"),
                    "tp3": extracted.get("tp3"),
                    "ticket": extracted.get("ticket"),
                    "confidence_score": extracted.get("confidence_score", 0.0),
                    "ai_rating": "HIGH_CONFIDENCE" if ranking > 75 else "PENDING_ANALYSIS",
                    "status": "DUPLICATE" if is_duplicate else "PENDING_REVIEW",
                    "is_duplicate": is_duplicate,
                    "is_spam": False,
                    "ranking_score": ranking
                }
                await asyncio.to_thread(self.db.save_signal, signal_data)
            else:
                # Spam, chat, or non-signal
                is_spam = extracted.get("is_spam", False) if extracted else False
                await asyncio.to_thread(self.db.save_signal, {
                    "message_id": msg["message_id"],
                    "chat_id": msg["chat_id"],
                    "timestamp": msg["timestamp"],
                    "status": "SPAM" if is_spam else "NOT_A_SIGNAL",
                    "is_spam": is_spam
                })

    async def start_loop(self, interval=10):
        log.info("Starting Async Telegram Extractor Background Service...")
        while True:
            try:
                await self.run_cycle()
            except Exception as e:
                log.error(f"Error in extractor loop: {e}")
            await asyncio.sleep(interval)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", type=str, help="Test a single message")
    args = parser.parse_args()
    
    extractor = TelegramExtractor()
    if args.test:
        async def run_test():
            res = await extractor.extract_signal(args.test)
            print(json.dumps(res, indent=2))
        asyncio.run(run_test())
    else:
        asyncio.run(extractor.start_loop())
