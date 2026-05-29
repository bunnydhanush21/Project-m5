import asyncio
import time
import cProfile
import pstats
import io

async def async_benchmark():
    start = time.perf_counter()
    # Simulating core execution pipeline running on Apple Silicon
    from trading.paper_exchange import PaperExchange
    from core.engine import EventEngine
    from ai.atlas_agent import ATLASStrategy

    exchange = PaperExchange()
    atlas = ATLASStrategy(provider="mlx", model="mlx-community/Llama-3-8B-Instruct-4bit")

    class DummyArgs:
        assets = ["EURUSD"]
        interval = "5m"
        mode = "paper"

    engine = EventEngine(exchange, atlas, None, None, DummyArgs())

    # Run setup tasks and tear down
    engine.running = False

    end = time.perf_counter()
    print(f"[Benchmark] Engine initialization took {(end - start) * 1000:.2f} ms")


def main():
    print("--- AI Bravo macOS/Apple Silicon Profiler ---")
    pr = cProfile.Profile()
    pr.enable()

    asyncio.run(async_benchmark())

    pr.disable()
    s = io.StringIO()
    sortby = 'cumulative'
    ps = pstats.Stats(pr, stream=s).sort_stats(sortby)
    ps.print_stats(20)
    print(s.getvalue())

if __name__ == '__main__':
    main()
