import os
import json
import asyncio
from dotenv import load_dotenv
from openai import AsyncOpenAI
import aiohttp

load_dotenv()

PROMPT = """
You are an AI Trading Assistant. The user will give you a natural language command to execute a trade.
Extract the following details and return a JSON object (and ONLY a JSON object, no markdown, no backticks).

Fields:
- action: "BUY", "SELL", "CLOSE_ALL", or "CANCEL_ALL"
- symbol: the asset ticker (e.g., "EURUSD", "XAUUSD"). Must be a string. Null if not applicable.
- risk_pct: the risk percentage (float). e.g., "risk 1%" -> 0.01. "risk 2.5%" -> 0.025. If not specified, default to 0.01.
- sl_pips: stop loss in pips (float). e.g., "10 pip stop loss" -> 10.0. If not specified, default to 10.0.
- tp_pips: take profit in pips (float). e.g., "20 pip tp" -> 20.0. If not specified, default to 0.0.

Example: "Buy EURUSD risk 2% with 15 pip sl and 30 pip tp"
{"action": "BUY", "symbol": "EURUSD", "risk_pct": 0.02, "sl_pips": 15.0, "tp_pips": 30.0}
"""

async def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY not found in .env")
        return

    # Using standard OpenAI endpoint, if using openrouter you would configure base_url
    # For now, we stick to OpenAI client pointing to OpenAI.
    client = AsyncOpenAI(api_key=api_key)
    
    # Connect to main engine via dashboard API
    DASHBOARD_URL = "http://localhost:5000"
    
    print("\n" + "="*50)
    print("🤖 TEXT-BASED TRADING AGENT")
    print("="*50)

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"{DASHBOARD_URL}/api/state") as resp:
                if resp.status == 200:
                    state = await resp.json()
                    user_state = state.get("user_state", {})
                    print(f"Connected to Engine. Balance: ${user_state.get('balance', 0):.2f}")
                else:
                    print("Could not fetch state from dashboard. Make sure main.py is running.")
        except Exception as e:
             print(f"Could not connect to dashboard: {e}. Make sure main.py is running.")
             return

        print("Enter your trade command natively (e.g., 'Buy EURUSD risk 2% with 20 pip SL').")
        print("Type 'exit' to quit.")
        print("="*50 + "\n")

        while True:
            try:
                cmd = input("Agent> ")
            except (KeyboardInterrupt, EOFError):
                break
            
            if cmd.lower() in ['exit', 'quit']:
                break
            if not cmd.strip():
                continue
                
            print("Thinking...")
            try:
                response = await client.chat.completions.create(
                    model="gpt-4o",  # or gpt-3.5-turbo
                    messages=[
                        {"role": "system", "content": PROMPT},
                        {"role": "user", "content": cmd}
                    ],
                    temperature=0.0
                )
                content = response.choices[0].message.content.strip()
                
                # Clean markdown if present
                if content.startswith("```json"):
                    content = content[7:-3]
                elif content.startswith("```"):
                    content = content[3:-3]

                data = json.loads(content)
                action = data.get("action")
                symbol = data.get("symbol")
                risk_pct = float(data.get("risk_pct", 0.01))
                sl_pips = float(data.get("sl_pips", 10.0))
                tp_pips = float(data.get("tp_pips", 0.0))
                
                print(f"Parsed Intent -> Action: {action} | Symbol: {symbol} | Risk: {risk_pct*100}% | SL: {sl_pips} pips | TP: {tp_pips} pips")
                
                if action == "CLOSE_ALL":
                    print("Closing all positions...")
                    async with session.post(f"{DASHBOARD_URL}/api/order", json={"action": "CLOSE_ALL"}) as resp:
                        print("Done:", await resp.json())
                    continue
                
                if action == "CANCEL_ALL":
                    print("CANCEL_ALL currently not supported via dashboard API.")
                    continue

                if action in ["BUY", "SELL"] and symbol:
                    # We simply delegate to the execute endpoint, which uses 0.01 fixed size for manual execution currently.
                    # Since risk based sizing requires deeper hooks, we will just use 0.01 lot for now for safety.
                    print(f"Executing {action} {symbol}...")
                    async with session.post(f"{DASHBOARD_URL}/api/execute", json={
                        "action": action,
                        "symbol": symbol,
                        "lot": 0.01 # Safe fixed lot
                    }) as resp:
                        res = await resp.json()
                        print(f"Result: {res}")
                else:
                    print(f"Action '{action}' requires a symbol, but none was understood.")

            except Exception as e:
                print(f"Error processing command: {e}")

if __name__ == "__main__":
    # Workaround for Windows/Mac asyncio issues if any
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting Agent.")
