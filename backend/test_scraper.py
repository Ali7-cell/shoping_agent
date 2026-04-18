"""
Standalone test script for the Daraz scraper.
Run from the project root (shoping_agent/):

    python -m backend.test_scraper

This tests the scraper IN ISOLATION - no agent, no MongoDB, no LLM.
"""
import asyncio
import sys
import os
import logging

# Fix Windows console encoding for emoji/unicode
if sys.platform == "win32":
    os.environ.setdefault("PYTHONUTF8", "1")
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Set up visible logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")

from backend.tools.daraz_scraper import scrape_daraz


async def test_scraper():
    print("=" * 60)
    print("[TEST] DARAZ SCRAPER - Isolated Test")
    print("=" * 60)

    test_cases = [
        {"query": "polo shirt", "max_price": 10000},
        {"query": "wireless earbuds", "max_price": 5000},
    ]

    for tc in test_cases:
        print(f"\n[SEARCH] Query: '{tc['query']}' | Max Price: {tc.get('max_price', 'N/A')}")
        print("-" * 50)

        try:
            results = await scrape_daraz(
                query=tc["query"],
                max_price=tc.get("max_price"),
                limit=5,
            )

            if not results:
                print("  [WARN] No products returned! Possible issues:")
                print("     - Playwright chromium not installed -> run: playwright install chromium")
                print("     - Daraz changed their page structure")
                print("     - Network issue / VPN required")
                continue

            print(f"  [OK] Got {len(results)} products:\n")
            for i, p in enumerate(results, 1):
                print(f"  {i}. {p.name[:60]}")
                print(f"     Price: Rs. {p.price:,}")
                if p.original_price:
                    print(f"     Original: Rs. {p.original_price:,}")
                if p.rating:
                    print(f"     Rating: {p.rating} ({p.reviews_count or 0} reviews)")
                print(f"     URL: {p.product_url[:80]}...")
                print()

        except Exception as e:
            print(f"  [ERROR] CRASHED: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()

    print("=" * 60)
    print("[DONE] Test complete.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_scraper())
